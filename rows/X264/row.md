---
order: 247
priority: S1
title: [Withhold uncalibrated density placebo verdicts](scope.md)
status: S1 EFA-081 reproduced, implementation reviewed, GCP verification pending
owner: audit/x264
next: Verify 75fbf84b9e6 on GCP, then finish the docs review and library PR.
---

## Log

- 2026-12-22: Claimed EFA-081 on audit/x264. X218 owns the red main repair.
- 2026-12-22: Plans #2080 landed rev 1. Independent review found one minor documentation issue, adopted in rev 2. No change to study law, scope or claims.
- 2026-12-22: Dispatched the unchanged eight-case regression trace at ba22c730a5d on GCP. See [progress](progress.md).
- 2026-12-22: Both density verdicts reproduced. Implementation, shared regression tests and docs pushed. First review found one major issue.
- 2026-12-22: Structural explanation fixed. Independent repeat review clean. Docs impact passed without waivers.
