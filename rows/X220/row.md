---
order: 203
priority: S1
title: [Match restricted mean support to the requested horizon](scope.md)
status: Closed EFA-037 in cleverly-tmle #1253
owner: Codex audit/x220
next: None. Acceptance verified.
---

## Log

- 2026-12-22 Codex claimed X220 after checking free rows, branches and open PRs.
- 2026-12-22 Claim merged in plans #1987. One fit reproduced the unsupported transfer at visit 4. See [progress](progress.md).
- 2026-12-22 Plans #1988 landed rev 1. Independent review found two minors. Rev 2 requires a populated band and a precise index entry. Both fixes preserve the scope and study decisions.
- 2026-12-22 Plans #1989 landed rev 2. The calibration table and G14 regression are pushed. The baseline failed the visit-4 assertion after the populated band and visit-5 checks passed.
- 2026-12-22 Independent reviews cleared the implementation at 508e3cd0c9e after the learner guidance fix. Main repair #1249 owns #1250.
- 2026-12-22 After #1249 merged, X220 synced without conflicts and passed targeted checks. Library [#1253](https://github.com/esbraun/cleverly-tmle/pull/1253) is in CI.
- 2026-12-22 CI found the missing treatment-level reader entry. Independent review cleared the exact pin and four direct policy controls in 51b9faddf9a.
- 2026-12-22 [Library #1253](https://github.com/esbraun/cleverly-tmle/pull/1253) merged as 9da9cde1316 after all three workflows passed on 51b9faddf9a. The 1,807 mixed-node, restricted mean, sweep and plot checks passed together. Post-merge verification confirmed unchanged estimates and intervals on the seed 191214 fit. Only the visit-5 contrast retained G14.survival. The visit-4 contrast and both single-arm reads were experimental. All 15 unweighted risk and band records were unchanged. No study result changed or required a rerun.
- 2026-12-22 Closed after [main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51044813705) passed on 9da9cde1316. The reviewed and merged trees are identical. No open findings or jobs.
