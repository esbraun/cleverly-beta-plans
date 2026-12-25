---
title: Narrow the support scopes that are wider than their studies
status: implementation phase; S1 and S2 ran and passed every gate. Registry edits wait for X330 part B (cleverly-tmle PR 1323); part A is in main
owner: X342 implementation thread
next: once PR 1323 merges, merge main into the branch, then the registry changes, tests, registration and docs ([plan](plan.md), sections 3, 4, 7 and 8)
---

## Log

- 2026-12-25: X342 opened from X330 part B.
- 2026-12-25: claimed for the plan phase. The code waits until X330 parts A and B are in cleverly-tmle main.
- 2026-12-25: plan phase done, plan rev 3. Two new studies, one narrower scope, two scopes kept because the numbers do not change.
- 2026-12-25: claimed for the implementation phase.
- 2026-12-25: S1 and S2 declared at cleverly-tmle `2a4b6a21`; two design reviews, no blocker. One runner brief for both.
- 2026-12-25: S1 and S2 ran, all gates green. No scope narrows on their account: `T12` keeps 3 columns at 40 clusters, `G08.in_sample` keeps its band kinds.
