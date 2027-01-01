---
priority: S3
title: [Three refuter studies and two learned-rule studies cannot be run again](scope.md)
status: build reviewed, waiting for a reading of the reviewer's test fix
owner: independent review (merge)
next: read e63ec9f9 on claude/project-thread-wit787, then open the PR with full-ci and merge on green
---

## Log

- 2026-12-30: X405 opened from the refits of X398. Ranked S3, with the reason in the scope.
- 2026-12-31: claimed for the plan.
- 2026-12-31: Rev 1 ready for independent challenge against cleverly-tmle 0f6148eb. The three JSON paths already work. Both learned-rule readers stop. The sweep also found a four-fold refusal in the arm-means study.
- 2026-12-31: Independent plan review: amend, then implement. 0 blockers, 1 major, 6 minors ([review](independent-plan-review.md)). The major: a withheld interval scored as a miss helps the controls and the .98 ceilings pass. Everything but the verdict functions is free to build.
- 2027-01-01: [plan rev 2](plan.md) answers all seven findings ([report](amendment-report.md)). Fold targeting projects to .8836 and is expected to turn red. The raw masks could not be recounted.
- 2027-01-01: Second reading of the plan: rev 2 is clear and free to build. The raw masks were recounted and match. Two notes for the build: three cells, not one, are expected red on a rerun.
- 2027-01-01: [Built](build-report.md) on main f53face3, branch codex/x405 at d87a53bf.
- 2027-01-01: [Independent build review](independent-review.md): 0 blockers, 1 major, 0 minors. The major, one runner check that always failed, is repaired in e63ec9f9.
