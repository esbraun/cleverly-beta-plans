---
priority: S3
title: [Withhold the total incidence when every follower fails, tested with seeded learners](scope.md)
status: plan rev 3 cleared by its independent review; ready to build; statistical
owner: local builds (plan)
next: build [rev 3](plan.md), the table commit of §3 first; the builder checks the changed text of [the second reading](independent-plan-review-repeat.md) before any code; the harness is frozen after the review of the build
---

## Log

- 2026-12-30: X408 opened. It takes over from X350, which closed with a documented limit.
- 2026-12-31: claimed for the plan.
- 2026-12-30: Rev 1 ready for independent review against f692d5fe. Reserved test undrawn.
- 2026-12-31: independent plan review: 0 blockers, 4 majors (intercept and slope working model, static hazard total, chance misses in part A, one processor type for part B), 4 minors. Not yet checked by the plan's author.

- 2026-12-30: [All eight findings checked](independent-plan-review-check.md). Rev 2 ready for implementation on 65054849. Reserved stream untouched.
- 2026-12-31: second independent reading. The eight findings are closed. Two new majors (false total under log and logit links, a table limit that a correct build would miss) and one minor, all repaired in rev 3 by the reviewer.
