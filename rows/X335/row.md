---
priority: S1
title: Check the learned regimen's variance for the covariance between folds
status: plan challenged and checked; plan rev 4 is next
owner: thread "Plan learned regimen interval fix [X335]"
next: amend the plan by [the check](independent-plan-review-check.md) (3 majors, 9 minors, all text), then one short repeat of the challenge on section 5. The code waits for [X332](../X332/row.md) on main
---

## Log

- 2026-12-25: X335 opened.
- 2026-12-27: triage at cleverly-tmle `0c2e4d0b`: real, S1. With no effects a `supported` 95% interval covers .87 ([scope.md](scope.md), Triage). Statistical. It follows X332.
- 2026-12-28: claimed for the plan and the plan review. The plan builds on X332's rule while its study runs.
- 2026-12-28: [plan](plan.md) rev 1. X332's term carries over, exactly, at any number of nodes. Pilots: no effect .878 to .947 at two nodes and .877 to .948 at three; a rule with one coefficient per arm .888 to .915. The label is `experimental` at every fit: the coordinator's choice, not the owner's, open to change until the code merges.
- 2026-12-28: [plan review](plan-review.md) of rev 1: amend then implement, 5 majors. A pair without followers would stop a fit that runs today; a rare arm at both nodes reads .930 and was not in the plan; the study sizes missed the .90 chance; a straddling SE ratio had no end; constant .05 at three nodes had no cell. Rev 2 answers all 16 findings. The mechanism is now refitted for each pair of folds, the study has cells for the rare arm and for .05 at three nodes, and its gated cells pass together with a chance of .94.
- 2026-12-28: the plan review's repeat found all 16 answers good and 4 minors, fixed in rev 3. The review is closed. Plan rev 3 (the commit that adds this line) waits for its independent challenge.
- 2026-12-28: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 3 majors, 9 minors, so no hold. The challenge found the three majors, all in the study: the rare arm with a known mechanism is a fit that the package refuses at its default bound; red cells for a rare arm and three options would ship at any value; fits that show no interval are not counted, and one such draw would stop the run. They close before the study is declared. The repair itself reproduces with new seeds.
