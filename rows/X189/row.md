---
order: 172
priority: S2
title: [Correct the omitted-variable benchmark denominator](scope.md)
status: S2 EFA-005 docs merged in cleverly-tmle #1289, main CI pending
owner: Codex X189
next: Verify main run 51403692484 and close. See [progress](progress.md).
fix: S2.3 | X189 | EFA-005 · Correct the omitted-variable benchmark denominator | [acceptance checks](scope.md#acceptance-criteria) and merge | Codex X189
---

## Log

- 2026-12-23: Codex X189 claimed EFA-005. Verify the guide example against current main.
- 2026-12-23: Reproduced on 6a08da3dad9. Reviewed and corrected both denominators and the double rounding in the manager example. Opened cleverly-tmle #1289.
- 2026-12-23: Cleverly-tmle #1289 merged at ceddc6a3db9 after 27 successful checks. Verified the reviewed guide on main.
