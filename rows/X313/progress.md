# X313 progress

## Current state

**State.** The plan phase is finished. [plan.md](plan.md) (rev 5) passed its fourth review with no blocker and no major finding ([plan-review-4.md](plan-review-4.md)), and the minor findings are written in.
Implementation waits on X318, whose helper `deciding_clusters_df` this row reuses.

**Branches.** None with commits. No cleverly-tmle code has been written. X318 is on `claude/project-thread-hp3eyb` @ b19edeba.

**Open PRs.** None.

**Running jobs.** None. Scratch: none. The pilot's saved fits were deleted. Scripts, tables and readings are in [pilot/](pilot/results.md), and `fresh.py`, `collect.py` and `collect_wide.py` redraw the fits from their fixed seeds.

**Open decisions.** One for Eric: may a descriptive label on 3% to 6% of the by-cluster fits of `ct_equal100` replace the 0.99 label bar, which closes the 0.2.12 exception (plan section 9, question 1)? The default being worked on is yes. Only the
declaration of 5.2 needs the answer. Questions 2 and 3 are settled as recommended, unless Eric says otherwise.

**Next step.** Start the implementation phase from a cleverly-tmle main that holds X318, or from its branch once its study passes. Read plan sections 2 to 4. The first commit is the fix for contrasts and ratios after repeated splits with its tests
(section 8, step 2). Then the implementation review, the 20,000-fit sizing pilot, and the declaration of 5.1. `few_cluster_point_estimands` stays on hold until its rerun ([rerun-fcpe/](rerun-fcpe/hold.md)) can start on the new rule.
