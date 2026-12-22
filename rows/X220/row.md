---
order: 203
priority: S1
title: [Match restricted mean support to the requested horizon](scope.md)
status: S1 EFA-037 mixed-node checks reviewed, CI running
owner: Codex audit/x220
next: Verify green jobs on 51b9faddf9a and merge #1253 before checking main.
---

## Log

- 2026-12-22 Codex claimed X220 after checking free rows, branches and open PRs.
- 2026-12-22 Claim merged in plans #1987. One fit reproduced the unsupported transfer at visit 4. See [progress](progress.md).
- 2026-12-22 Plans #1988 landed rev 1. Independent review found two minors. Rev 2 requires a populated band and a precise index entry. Both fixes preserve the scope and study decisions.
- 2026-12-22 Plans #1989 landed rev 2. The calibration table and G14 regression are pushed. The baseline failed the visit-4 assertion after the populated band and visit-5 checks passed.
- 2026-12-22 Independent reviews cleared the implementation at 508e3cd0c9e after the learner guidance fix. Main repair #1249 owns #1250.
- 2026-12-22 After #1249 merged, X220 synced without conflicts and passed targeted checks. Library [#1253](https://github.com/esbraun/cleverly-tmle/pull/1253) is in CI.
- 2026-12-22 CI found the missing treatment-level reader entry. Independent review cleared the exact pin and four direct policy controls in 51b9faddf9a.
