---
priority: S1
title: [Repair the risk ratio of two static arms when a risk is near 1](scope.md)
status: merged, cleverly-tmle PR 1400 (30b94302)
owner: local builds (build), cleverly-tmle branch codex/x395
next: nothing
---

## Log

- 2026-12-30: X395 opened from the check of X352's plan challenge (its finding M3). Ranked S2, with the reason in the scope.
- 2026-12-30: claimed for the plan.
- 2026-12-30: raised to S1. 2,661/2,985 shown supported intervals covered at 15 folds ([search](probes/search.txt)).
- 2026-12-30: S1 confirmed in a second stream (2,706/3,060). Plan rev 1 ready for independent challenge.
- 2026-12-30: [independent review](independent-plan-review.md) of rev 1: amend, then implement. 0 blockers, 1 major, 6 minors. The rank S1 holds on fresh draws (.889 of 2,897 `supported` fits). M1: the wider t on both sides is not needed. Without it the coverage holds and the added length is about half.
- 2026-12-31: [second round](independent-plan-review.md#second-round-rev-2) on rev 2: cleared, 0 blockers, 0 majors, 1 minor (a note for the builder). All seven findings are answered. About a third of the replay is done, with four `experimental` readings moved and no verdict. The rest has a script and a brief for two runners.
- 2026-12-31: the replay of the thirty studies is complete and [read](audit-run/reading.md). 53 of 444,600 readings move, six of them `supported`, and no study verdict changes. No rerun.
- 2026-12-31: closed when X413 took it in, and opened again the same day. X413 must leave every number bit-identical, and this row changes an interval. Plan rev 2, its cleared review and the finished audit stand. X334 is on main (`83bee4ba`), so only X352 is left to wait for.
- 2026-12-31: for the build: the [rule on cautions](../../guide/cautions.md) replaces the label. The label that the plan sets is built as planned while X413 has not merged. `thin_data` (`few_events`, the rarer outcome of each arm) is the caution of the same laws, so X413 can carry it over.
- 2026-12-31: the build starts from the reviewed branch of X352 (`3d3b8861`), whose library code is final, and does not wait for its merge. If X352 changes its rule, the build stops.
- 2026-12-31: [built](build-report.md) at 71983abf. The pilots go from 90.2, 90.9 and 84.6% to 95.8, 96.3 and 95.7%, ordinary data stay at 96.1%. No verdict of a registered study changes. Open: section 6 of the plan names an omitted-variable bound for `rr`, which the library refuses.
- 2026-12-31: [build review](independent-review.md): 0 blockers, 1 major (five planted faults passed the tests, the code is right; tests added in cbdf0d02), 0 minors. The refusal of the omitted-variable bound for `rr` is right, the sentence in plan section 6 was not. [Design review](design-review.md) of the study: cleared.
- 2026-12-31: [the study passes](study-reading.md), all 8 cells. Coverage .960 to .966, today's interval .844 to .915 in the three laws near 1. Registered at baa00fec. The added tests are read and complete (`1ef352e7`).
- 2026-12-31: [registration read](registration-reading.md): clear, 0/0/3. The three minors are taken (49c7f44d).
- 2027-01-01: X352 is on main and taken in (4812898a). The one conflict was two neighbouring docstring entries. Hold cleared: build, study and registration are reviewed. The static tier passes in a full checkout (12,482), and so do the audit, evidence and route tests of the touched studies and the docs build.
- 2027-01-01: [cleverly-tmle PR 1400](https://github.com/esbraun/cleverly-tmle/pull/1400) merged as `30b94302`, full CI green (50 jobs). Known limit: 25 against 475 rows at risks .60 and .99 stays at 92.8%, the rule rarely applies there.
