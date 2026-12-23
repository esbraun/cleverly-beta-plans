---
order: 273
priority: S1
title: [Address supported dose interval undercoverage](scope.md)
status: S1 EFA-107 fixed
owner: thread "Implement dose-response interval fix [X290]"
next: None. The band correction and intervals on heavy-tailed laws stay with roadmap X95.
---

## Log

- 2026-12-23 Claimed by thread "Fix dose interval undercoverage [X290]". Plan phase, on cleverly-tmle `claude/project-thread-9cnzz0` once code starts.
- 2026-12-23 Confirmed on `ba22c730a`. [Pilots](pilot/README.md) compared six interval rules; [plan](plan.md) rev 1 adopts the skew-widened t.
- 2026-12-23 [Review 1](plan-review-1.md): 1 blocker, 6 major, all adopted in rev 2. The registered study stands; a new near-floor record carries the evidence.
- 2026-12-23 [Review 2](plan-review-2.md): no blocker, 3 major on label wiring and wording, adopted in rev 3.
- 2026-12-23 [Review 3](plan-review-3.md): implement, no blocker or major. Its small findings are in rev 3.1. Plan phase done, handed off.
- 2026-12-23 Claimed by thread "Implement dose-response interval fix [X290]". Implementation phase, on cleverly-tmle `claude/project-thread-khkd7t`.
- 2026-12-23 The declared run passed (25 of 25 property rows, 4 of 4 primary). cleverly-tmle PR 1291 merged as `b35e807f`.
