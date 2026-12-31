---
priority: S3
title: [Withhold the total incidence when every follower fails from one of several causes](scope.md)
status: closed with a documented limit; no plan, no code
owner: none
next: none; X408 goes on from the independent reading
---

## Log

- 2026-12-27: X350 opened, found by the check of [X347](../../archive/closed/2026-12-29-X347.md) (finding E1).
- 2026-12-30: claimed for the plan.
- 2026-12-30: the claim moved from the local builds to a Claude thread, for the plan only. No plan work had started.
- 2026-12-30: the final test ran once. Limit B1 is missed (8 of 60 hazard fits moved by more than 1e-9), so [the plan stops](stopped.md). A diagnosis afterwards shows main moving as much against itself.
- 2026-12-30: the coordinator allowed one more test, if an independent reader first agrees with [its limits](limits-2.md). The first miss stays on record. Eric was told and can stop it.
- 2026-12-30: the independent reader said yes to question 1 and no to question 2 ([reading](independent-limits-reading.md)). By the rule in limits-2.md the row closes. The second test was not run and seed 20270101 was not drawn.
- 2026-12-30: it closes with a documented limit, for two reasons: the first test missed its limit B1, and the independent reader said no to the new one. The limit goes into the docs of cleverly-tmle by a small PR. The reader traced the miss to an outcome tree without a seed; checked on 60 new samples, 8 fits move without a seed and none with one. The free row X408 starts from there.
- 2026-12-31: the limit is in cleverly-tmle's docs (PR 1383, merge 65054849), after [a reading](docs-reading.md) with two majors, both corrected. Closed.
