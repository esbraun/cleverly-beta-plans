# X343 progress

## Current state

- State: the rule and its tests are on the branch, with main taken in. The census met the plan's stop. Plan rev 10 answers it and waits for its independent review.
- Branches: cleverly-tmle `claude/project-thread-e1wmkx`, from main `6c3037ae`.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: the independent review of rev 10 (the sections its header names). Beside it, the code of the new study `working-model-few-events`. No launch before the reviews are closed.

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-27: claimed for the plan phase, S2.
- 2026-12-27: [plan](plan.md) rev 1 and its [probes](probes/results.md).
- 2026-12-27: [plan review](plan-review.md), verdict replan. Plan rev 2 with new [probes](probes/results.md).
- 2026-12-27: [second plan review](plan-review-2.md), verdict replan. Plan rev 3, all probes run again.
- 2026-12-28: [third plan review](plan-review-3.md), verdict amend. Plan rev 4, all probes run again.
- 2026-12-28: [fourth plan review](plan-review-4.md), verdict implement. Plan rev 5: text corrections.
- 2026-12-28: [independent challenge](independent-plan-review-check.md) of rev 5: 0 blockers, 3 majors. Plan rev 6.
- 2026-12-28: [repeat of the independent review](independent-plan-review-2-check.md): 0 blockers, 1 major. Plan rev 7, all probes run again.
- 2026-12-28: [review of the top group](independent-plan-review-3-check.md): 0 blockers, 1 major. Plan rev 8, final.
- 2026-12-28: the rule, its memory prediction and 133 tests, on the branch at `4bfe8a20` and one commit after it. No estimate, influence curve or standard error differs from main in 154 estimates on all routes.
- 2026-12-28: where the code goes beyond the text of the plan. The rule has its own module, `inference/_silent_outcomes.py`. A leading set of fewer than three entries counts only when at least two rows hold its value, beside the 5% of the block. The reported variance is the centred form. A contrast of two causes under replicate refits reads `replicate_refit_plugin`, because the refits lose the group. A group read only through a product (2a, 3 (b)) was withheld on all 60 seeds tried, and its test pins that.
- 2026-12-28: [census](probes/results.md), section 10: `rows_hazard` and `rows_competing` lose about a tenth of the intervals of A V. Five other bounds and three other cuts were compared, and none passes there without showing bad intervals elsewhere. Plan rev 9 keeps the rule and changes the two cells.
- 2026-12-28: [fifth plan review](plan-review-5.md) of rev 9, verdict amend: 1 blocker, 4 majors, all accepted. Plan rev 10. The two registered cells keep their law and are published red; larger laws become new cells of the new study.
