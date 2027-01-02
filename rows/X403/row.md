---
priority: S3
title: [Report no interval for one split of a repeated fit](scope.md)
status: merged as cleverly-tmle PR 1408
owner: independent review (merge)
next: nothing
---

## Log

- 2026-12-30: X403 opened from X310's repeat reviews.
- 2026-12-31: claimed for the plan.
- 2026-12-30: plan rev 1 ready for independent challenge on the pinned tmle base. S3 retained.
- 2026-12-31: [Independent review](independent-plan-review.md) of plan rev 1: amend, then implement, 0/2/3. One split counts as diagnostic use. Structural fits show the same defect as `supported` at two folds, and a ratio's spread needs its scale.
- 2026-12-31: kept by the owner's choice of [cautions](../../guide/cautions.md), and smaller: one split of a repeated fit shows no interval. No label work. X391, which its plan cites, merged into [X413](../X413/scope.md): its interval stays and carries a caution, so nothing is withheld there.
- 2027-01-01: [Checked all five findings](independent-plan-review-check.md). Rev 2 includes structural splits, spread scales and the X413 handoff.
- 2027-01-01: The [independent review](independent-plan-review.md) read the amendment and cleared rev 2, 0/0/0.
- 2027-01-01: [Built](build-report.md), joined with main f53face3, branch codex/x403 at 2a572f1a. The last commit changes tests only: eight newer tests of main read interval fields from the public split records and now read the full ones.
- 2027-01-01: [independent review](independent-review.md) of the build: 0 blockers, 1 major, 3 minors, all repaired in e2f757a2. The major: a study reader from newer main would have recorded every repeated fit as an error. No study rerun.
- 2027-01-01: e2f757a2 read: one more test needed the new field name, repaired in 7a5fe794; nothing else open. Joined with main 99dbbbdf, where X372's score bound now reads the full records. cleverly-tmle PR 1408.
- 2027-01-02: merged as cleverly-tmle PR 1408 (23fa09e1). CI found four more test files that used the old field name, repaired in 2f88f63b and f0abd421; a second reading found that one repair hid a wrong estimate in a split, closed in 8c4accd7. The `full` profile passed on 8b9193ba. No estimate moved and no study was rerun.
