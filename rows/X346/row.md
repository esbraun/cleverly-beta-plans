---
priority: S1
title: [Make a result own its data and its learners](scope.md)
status: "done: part A is pull request 1342, part B is pull request 1348"
owner: part A thread "Stop results reading edited data [X346]"; part B thread "Stop results reading edited learners [X346]"
next: "none"
---

## Log

- 2026-12-25: X346 opened.
- 2026-12-25: claimed for triage, the plan and the plan review.
- 2026-12-25: triage: real, and wider than reported. 233 of 253 kinds of fit keep the caller's own learners.
- 2026-12-25: raised to S1: the data is shared too. After `df.loc[mask, "Y"] = 0` the next estimate from the same study goes from 1.48 to -1.94 with no warning.
- 2026-12-25: [plan](plan.md) rev 1: copy the data when a container is built (part A), and the settings when a fit starts (part B). Tried on a scratch copy: no number moves in 253 fits.
- 2026-12-27: plan review: amend. Confirmed by a run each: the copy broke `simulated_confounding` for questions that hold a learner (blocker), and four majors. Rev 2 closes them; no number moves in 253 fits.
- 2026-12-27: repeat review of rev 2: the blocker is closed; two majors in routes it had not reached (a user's own method class, a pandas Series regimen). Rev 3 closes them.
- 2026-12-27: takes the statistical path: the fix leaves every rule as it is, but the label and the refits that a kept result reports after an edit change.
- 2026-12-27: [independent challenge](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 0 blockers, 3 majors, 8 minors. The challenge of the plan found the majors: the 1% stop rule was met by the prototype and names no benchmark, `refit` keeps the caller's fold labels, and a frozen learner stays shared. No hold, no repeat.
- 2026-12-28: rev 4 closes the challenge. The first prototype broke rev 3's 1% time limit (2.0% to 2.8%). The cheaper copy costs 0.3% to 0.4% at n = 600. The limit is reworded with a named benchmark after that result, so the owner decides whether part B goes on under it.
- 2026-12-28: part A built on `claude/project-thread-1csfm8`. 850 estimates in 253 kinds equal main bit for bit. The read-through of rev 4 and the tests found four gaps in part A, closed in the code: `owndata` misses a nullable pandas column, which returns its own array; the mediation confounder and the arrays of `CaseControlRecord` were in no step; and a pickle round trip fails on a polars object column.
- 2026-12-28: [implementation review](implementation-review.md) of part A: 0 blockers, 1 major (five older tests wrote into a container), 6 minors, all closed or, for `DRTMLE(evaluation=)`, in part B's plan.
- 2026-12-28: [independent review](independent-review.md) of the finished part A and its [check](independent-review-check.md): 0 blockers, 0 majors, 4 minors, 1 not a defect. The review of the finished change found the minors; the Arrow slice is closed at `d88c3254`. Hold lifted, no repeat.
- 2026-12-28: the owner decided to keep part B under the named benchmark of plan section 2a.4 (copy at most 1% of a refit in `refute` at n = 600), knowing that the limit was reworded after the first prototype broke it.
- 2026-12-28: part B claimed. X341 is on main, so nothing blocks it.
- 2026-12-28: part B built at `002977eb0`. 850 estimates in 253 kinds equal the base bit for bit. The stop rule is not met: the copy is 0.30% to 0.33% of a refit in `refute` at n = 600, limit 1%.
- 2026-12-28: part A merged, pull request 1342, merge commit `7780ae27`, every CI job green on `23f9b92d`.
- 2026-12-28: [implementation review](implementation-review-part-b.md) of part B: 0 blockers, 2 majors (a prefitted learner inside a dict stayed shared; two tests could not fail), 7 minors, all closed at `d2798f322`.
- 2026-12-28: [independent review](independent-review-b.md) of the finished part B and its [check](independent-review-b-check.md) at `16edcbdd`: 0 blockers, 2 majors, 6 minors. The review of the finished change found the majors: a prefitted model in a dict stayed shared (main does the same; closed at `d2798f32`), and the parity test of `refute` compared a one-line text (closed by the [patch](evidence-review/part-b-fix.patch), for `16edcbdd`). Hold lifted, no repeat.
- 2026-12-28: part B: the checked patch taken unchanged at `e4da3c0f5`; pull request 1348 opened. Stop rule on `16edcbdd`: 0.31% to 0.35%, limit 1%. Left open by the check as optional: items of an object Series and a `bytearray` regimen stay shared, and the learner label of a `RandomState` holds its address.
- 2026-12-28: full CI on 1348 found two defects that both reviews missed, closed before the merge: a joint learner (`TDTransformer`, `fit_panel` and no `fit`) was not copied, and `refute` failed on a user's wrapper around an estimator. The local checks had left out the torch tests and `test_refutation_gate.py`.
- 2026-12-28: part B merged, pull request 1348, merge commit `1866b62e`, every CI job green on `e103987d`. Merged with main at `a8c1f366`, the static tier and the targeted tests passed.
