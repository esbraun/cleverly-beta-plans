---
order: 247
priority: S1
title: [Withhold uncalibrated density placebo verdicts](scope.md)
status: S1 EFA-081 reproduced, verified on GCP, cleverly-tmle PR #1284 merged, main verified
owner: audit/x264
next: Complete.
---

## Log

- 2026-12-22: Claimed EFA-081 on audit/x264. X218 owns the red main repair.
- 2026-12-22: Plans #2080 landed rev 1. Independent review found one minor documentation issue, adopted in rev 2. No change to study law, scope or claims.
- 2026-12-22: Dispatched the unchanged eight-case regression trace at ba22c730a5d on GCP. See [progress](progress.md).
- 2026-12-22: Both density verdicts reproduced. Implementation, shared regression tests and docs pushed. First review found one major issue.
- 2026-12-22: Structural explanation fixed. Independent repeat review clean. Docs impact passed without waivers.
- 2026-12-22: Matched all 158 refits on GCP. Targeted tests, docs and claim review passed. Opened [cleverly-tmle #1284](https://github.com/esbraun/cleverly-tmle/pull/1284).
- 2026-12-22: Full CI exposed a missing mismatch mapping in the shared summary test. Fixed at a909f8bff3d. Independent review and 15 focused checks passed.
- 2026-12-23: [PR #1284](https://github.com/esbraun/cleverly-tmle/pull/1284) merged as 3c03a639b12 after [full CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51270162315), verification and docs impact passed. Both density verdicts are descriptive, classifier controls retained, all 158 matched refit pairs unchanged.
- 2026-12-23: [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51302178156) passed on the merge. GCP cleanup verified. Fixed traces, the plan and reviews remain at the archived commit.
