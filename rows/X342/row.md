---
title: Narrow the support scopes that are wider than their studies
status: both studies registered and scope changes merged (cleverly-tmle #1330 merged)
owner: X342 implementation thread
next: Confirm close-out with the row owner and archive when complete.
---

## Log

- 2026-12-25: X342 opened from X330 part B.
- 2026-12-25: claimed for the plan phase. The code waits until X330 parts A and B are in cleverly-tmle main.
- 2026-12-25: plan phase done, plan rev 3. Two new studies, one narrower scope, two scopes kept because the numbers do not change.
- 2026-12-25: claimed for the implementation phase.
- 2026-12-25: S1 and S2 declared at cleverly-tmle `2a4b6a21`; two design reviews, no blocker. One runner brief for both.
- 2026-12-25: S1 and S2 ran, all gates green. No scope narrows on their account: `T12` keeps 3 columns at 40 clusters, `G08.in_sample` keeps its band kinds.
- 2026-12-26: CI repair on cleverly-tmle #1330 at `4e5fb952`. See [progress](progress.md).
- 2026-12-26: Review and CI complete. Merged at `9147709c`. [#1331](https://github.com/esbraun/cleverly-tmle/pull/1331) now checks beta quantiles before the test matrix.
