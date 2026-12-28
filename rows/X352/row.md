---
priority: S1
title: [Repair the ratio of two policies that differ on few rows](scope.md)
status: paused; the independent challenge of the plan is back and its check against plan rev 8 (commit `92c416e3bd43`) waits for a free slot
owner: thread "Plan fix for ratios of similar policies [X352]"
next: check the challenge (branch `claude/x352-independent-plan-review`, commit `d615c8420a6b`) against plan rev 8, close the confirmed findings and the open route of separable plans (log), then the code once X334 is on main
---

## Log

- 2026-12-28: X352 opened.
- 2026-12-28: ranked S2 and claimed for the plan. In a first pass of package fits the interval misses at .77 to .83 in the worst laws, but every ratio of two policies reads `experimental`, so no wrong interval is shown as `supported`. The ratios that do read `supported` compare two static arms, which this fault does not reach.
- 2026-12-28: ranked again, now S1. The first rank was wrong: the indirect effect of a mediation fit is a ratio of two means that share every treated row, and with a mediator-outcome confounder it reads `supported`. Its interval covers .753 at 2,000 rows with a risk near .01 (evidence/mediation.txt).
- 2026-12-28: plan rev 1 written, against X334's plan rev 6.
- 2026-12-28: [plan review](plan-review.md) of rev 1: 0 blockers, 4 majors, 6 minors. All adopted in rev 2, which adds `paf`, a second `supported` route.
- 2026-12-28: plan rev 3 follows X334's plan rev 7 and takes over `par` and the indirect mediation effect as a difference from X334. Finding for a new row: the ratio and difference of two static arms where few rows of one stratum decide (evidence/static_sparse.txt).
- 2026-12-28: [second review](plan-review-2.md), of rev 3: 0 blockers, 4 majors, 5 minors. All adopted in rev 4, which takes in the effects of incremental mediation, a third `supported` route.
- 2026-12-28: [third review](plan-review-3.md), of rev 4: implement, 1 minor on wording, fixed in rev 5. Waiting for the independent challenge.
- 2026-12-28: X334's [checked challenge](../X334/independent-plan-review-check.md) reaches this row. B3 (one unit in two groups) reaches the longitudinal ratios: .670 at worst in a search and .826 in package fits, .935 and .999 with the repair, in rev 6. B1 (policies that agree on every row) reaches `ratio()`, which reads `experimental` already and gets the reason. M4 (audit of registered studies) is taken over. B2 and m2 come with X334's formula. M1 to M3 and m1 concern X334's own text and evidence.
- 2026-12-28: [fourth review](plan-review-4.md), of rev 6: implement, 5 minors on wording and order, all adopted in rev 7. Rev 7 matches X334's plan rev 9 (`189f025f`); its reference formula gives the same output as before in the row's one-group scripts (small runs of nodes, pilot, mediation and paf, compared line by line). Waiting for the independent challenge.
- 2026-12-28: plan rev 8 takes the two repairs of X334's [checked repeat](../X334/independent-plan-review-repeat-check.md) unchanged: both orders of the node weights, and refits of every replicate that can turn.
- 2026-12-28: the independent challenge is back, on branch `claude/x352-independent-plan-review` at `d615c8420a6b`, not yet checked. The row is paused, because fewer rows are to be open at once. The check must come from a session that did not write the plan. X334's plan is now rev 10 (`712507b9`), and its rule is the one that plan rev 8 states. The plan's next revision should cite rev 10.
- 2026-12-28: X334's plan rev 11 (`9e115252`, section 3, item 6) settles two cases that this row shares. The plan's next revision takes them and cites rev 11. The chance to be observed, in the order of the node weights, is the one at the group's own level; where a fit has none there, it is left out for the whole group and the cuts over followers are read at that node too. For the mean over splits of a learned rule, the added variance is the square of the mean of the splits' square roots.
- 2026-12-28: a gap in plan rev 8, found through X334's plan rev 12 (`8fa8fdea`, section 2, "Separable effects"): the plan does not name ratios of two separable plans, a longitudinal route. X334 forms their groups per hazard factor and level, from the gap of the two covariate numerators. For a ratio the slopes probably multiply the numerators first, but this is **not tested**. It also has to be reconciled with section 2, where the unsloped gap sets the groups and the shared rows are a group of their own. The next revision adds the route with a search and a test, or takes it out of scope with its label, before the code.
