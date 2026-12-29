# X343 progress

## Current state

- State: finished, in cleverly-tmle PR 1363, which waits for its checks. The reviews are closed.
- Branches: cleverly-tmle `claude/project-thread-e1wmkx`.
- Open PRs: cleverly-tmle 1363.
- Running jobs: none.
- Open decisions: none.
- Next step: merge PR 1363 when every check is green, then close the row.
- PR body: [pr-body.md](pr-body.md).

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
- 2026-12-28: [independent review of the plan](independent-plan-review-4-check.md): 0 blockers, 0 majors, 2 minors. The table of the noise bounds is in [results](probes/results.md), section 10. The page of the thin-cell study gets the withheld share of each coefficient beside the share of lost fits, and the coverage of the withheld intervals split at .30 (.969 below, .679 above). `inference.md` says that 140 and 200 rows are no minimum.
- 2026-12-28: the code of the new study `working-model-few-events` and its design test. Where it goes beyond section 5.1: (1) hazard fits estimate the treatment, because a hazard fit cannot declare one at several nodes, and use `tol=1e-3`, because one two-cause fit took up to 73 s at the default. (2) A replicate draws samples until the rule shows the interval. The coverage gate reads that fit, and the control the first fit that main shows. (3) 16,000 replicates for `ipsi_dose` and `dose_spread` and 4,500 for `survival_early` and `hazard_causes`. (4) `dose_spread` has no gate on the intercept, because the high doses reach it. (5) The intercept gate reads "withheld in at most 1% (exact 99% limit)" in place of "always shown". In the dose cells the intercept shares its slope with the high doses, so it reads them a little: one of 87 smoke fits of `continuous_dose` lost it at a share of .15, and none of 1,500 others.
- 2026-12-28: [implementation review](implementation-review.md), 1 blocker, 6 majors, 4 minors, all fixed at `440a2eeb`.
- 2026-12-28: [design review](design-review.md) of the new study and of the rerun of two `projection-thin-cells` cells, verdict queue after fixes: 1 blocker, 7 should-fix, 5 nits, all handled at cleverly-tmle `d2ae27d3`, which has main at `d0610cb4`. Two laws changed. `blip_group` has a cost uniform on .9 to 1.1, because on .5 to 1.5 the old intervals covered .955 in the pilot. `loss_confounded` has twice the confounding. The sizes of `hazard_140` and `competing_200` wait for their pilot, and then the review is repeated on them and on the fixes. The library code is that of `440a2eeb` plus main.
- 2026-12-28: findings of the independent review of the change at `440a2eeb`, repaired at cleverly-tmle `6ad822cd`, plan rev 11. The [reviewer's law](probes/silent_cell_costs.py) (a silent cell of 150 rows beside costs near .1) showed 60 of 60 silent samples and shows none now. A second form, in which the costs of the other cells follow a covariate that the fit reads, showed 60 of 60 and shows 10, with shares of .07 to .10: the allowance is capped at the noise of the whole node, and that limit stays. [Paired readings](probes/netting_compare.py) of 40 to 80 fits of every study cell changed two decisions, both `loss_terms` B1 (one more withheld of 40 and of 77), and none of 80 in `hazard_140` or `competing_200`, so the pilots stand. The intercept gate reads the first shown fit of each replicate, and no gate passes on a sample that is not full. A contrast keeps the label of a coefficient it reads, as it does for the label of few rows; this is documented and not changed, because the support record from before the label is not kept, and later restrictions would not reach a stored one.
- 2026-12-28: `net_parts.patch` taken unchanged, with the texts that both checks ask for. The pilots of `loss_terms` (162 and 103 of 2,000 withheld, limit 12%), `loss_nodes` (89 and 1, limit 10%) and `hazard_causes` (2,521 of 2,589 silent fits withheld, limit .85) were read again under the final rule.
- 2026-12-28: [repeat of the design review](design-review-2.md), three rounds at `859a661a`, `41f64336` and `363cc3d8`: 2 blockers and 1 should-fix, all in the checks around the runs, all fixed. The merge of the rerun fits moved keys again with the rule on and holds the shards' rows to that. A larger hazard cell that lost a fit passes no gate. The last verdict is "queue as is", and the study is declared at `363cc3d8`. Small two-shard runs with a merge work for both drivers.
- 2026-12-29: both runs joined at `363cc3d8`. `working-model-few-events` passes all 142 gates. The rerun of `projection-thin-cells` has 9 red gates in the six coefficients declared in advance (withheld 8.54% and 22.3%; the A V slopes of `rows_competing` also have SE ratios of 1.070 and 1.122). Every other cell keeps its gates.
- 2026-12-29: X337 (PR 1359) merged first. Its `separated_score_plugin` takes precedence for a silent group with its own column, so four tests and the method page changed. 100 draws of every cell of the new study and 60 of the two hazard cells were fitted again after it. The hazard cells are bit-identical. In the new study only silent samples newly lose an interval (8 in `survival_early`), so both results stand, with rows in `recorded-before.md`.
- 2026-12-29: a clipped cumulative bound (X340) gives a coefficient no status, so a silent coefficient keeps `few_deciding_units_plugin`. A test holds that.
