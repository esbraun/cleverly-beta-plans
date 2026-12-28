---
priority: S1
title: [Hazard survival fits accept a policy level that nobody received after an unseen history](scope.md)
status: implementation started; branch `claude/project-thread-wxqcm9` in cleverly-tmle
owner: thread "Build interval rule for unseen histories [X355]"
next: the count of plan section 5, then code 1 to 7 with T1 to T9
---

## Log

- 2026-12-28: X355 opened from the second repeat of X347's plan challenge.
- 2026-12-28: ranked S1 and claimed for the plan. The fault reaches a fit that reads `supported`: three visits, 2,000 rows, a policy that starts treatment late and data in which nobody did. The hazard fit averages .221 for a true risk of .274 with a mean standard error of .008, so its interval covers in 0 of 100 samples, and it matches support row G62.three_node. The iterated mean accepts the case too, with .220 and 0 of 100 (`experimental`).
- 2026-12-28: Plan rev 1 written. It refuses a policy that would send 10 or more units to a history that none of them has, on every sequential route, and extends the shipped positivity warning to policy nodes. No new study is expected.
- 2026-12-28: The [first plan review](plan-review.md) found 1 blocker, 6 majors, 5 minors and 1 nit: the count of rev 1 started again at each history, so it passed a policy that sends 45% of its population to an empty history (coverage .08 to .20 at n = 2,000).
- 2026-12-28: Plan rev 2. It carries the policy's share forward through every visit, compares the error it could cause with the fit's own standard error, and withholds the interval instead of refusing the fit. A cutoff by sample size alone was tried and dropped, because it hides sound intervals in registered long-horizon cells.
- 2026-12-28: The [second plan review](plan-review-2.md) confirmed the rule for means and reported contrasts and found 1 blocker and 3 majors: ratios, user contrasts and working-model coefficients only inherited the status (a ratio of two similar policies covers 0 of 30), a tilt followed by a fixed level was left out, few-cluster labels show their interval, and refits with the status would have counted as failed.
- 2026-12-28: Plan rev 3. Every derived quantity carries its own possible shift through its gradient, tilts count as draws, and refits with the status do not fail.
- 2026-12-28: The [third plan review](plan-review-3.md) read only the changes: no blocker, 1 major, 3 minors, all adopted in rev 4. The major is a working-model coefficient that compares baseline groups, whose shift cancelled.
- 2026-12-28: The [independent challenge](independent-plan-review.md) of rev 4, [checked](independent-plan-review-check.md) by a session that did not write the plan: 2 blockers, 2 majors, 4 minors and 1 nit confirmed. The share was averaged over the units that hold a history and not over the policy's population (.011 for a true .19), and a working-model coefficient could escape when the missing history sits in one baseline group. The row is on hold until a repeat has read the fixes.
- 2026-12-28: Plan rev 5. The share comes from the fit's own weights, unit by unit, and matches the move of the refitted estimate on every law tried with a fitting treatment model. A tilt visit adds nothing. Cost and harm were measured again with real fits, and the registered long-horizon contrasts and few-cluster cells from 14 clusters on lose nothing in the samples fitted.
- 2026-12-28: Found on the way: `RieszLTMLE` stops with `KeyError: 1.0` on every known policy, also with full support (`riesz/longitudinal.py:679`). It needs a clear refusal and its own row.
- 2026-12-28: The [fourth plan review](plan-review-4.md) read rev 5's changes: 2 blockers with a narrow reach, 2 majors, 4 minors, 1 nit. Weights cut by an explicit bound hid most of the share (34 of 100 harmful intervals shown), and a tilt with declared probabilities was counted as nothing.
- 2026-12-28: Plan rev 6 adopts all of it: the weight before its bound, the part of a tilt that the treatment model's term does not cancel, and the held cells of the hazard paths. The share now agrees with the move of the refitted estimate in every case tried with a treatment model that fits, and in all tilt cases.
- 2026-12-28: The [repeat](independent-plan-review-repeat.md) of the challenge closed the finding on working models. Its [check](independent-plan-review-repeat-check.md) confirmed 1 blocker: the part of the rule for tilts failed with three or more levels, and also, which the repeat had not seen, where every unit that takes a level is censored (coverage .48 with the interval shown). It also confirmed that the few-cluster count had left out contrasts the study composes itself.
- 2026-12-28: Plan rev 7 takes the check's formula and edits unchanged. All 8,000 registered draws at 16 clusters were run for two designs, and no verdict on coverage turns.
- 2026-12-28: The [fifth plan review](plan-review-5.md), a short repeat on the tilt formula, found it right without a binding bound, and 1 blocker of narrow reach: after a weight that a bound cuts, the rule said that no shift was possible where the estimate moves by up to 5.7 standard errors. Plan rev 8 takes its correction unchanged.
- 2026-12-28: The [sixth plan review](plan-review-6.md), by a session that wrote neither the plan nor the correction, read only that correction: no blocker or major, and the hold can be lifted. Plan rev 9 states the limit it found (a bound that cuts together with an earlier regression without the needed interactions). The hold is cleared and the plan is final.
- 2026-12-28: claimed for the implementation.
