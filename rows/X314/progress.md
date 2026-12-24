# X314 progress

## Current state

Plan amendment under [outside review hold](independent-plan-review.md). No new VM, replacement, sizing, registration, library PR or release. X314 owns the solver diagnosis and warning redesign. No decision for Eric.

- Frozen pilot plans `codex/x314-pilot-ckpt` @ 11b74042d4ff, library `codex/x314-sparse` @ b8036ff0f3dc. The D/W [extension](extension-brief.md) at plans 966146db7188 used library `codex/x314-harness` @ e8935ffeb594. Preserve the earlier procedure as historical. The forecast on `codex/x314-predictive` @ fc4b3f216c0 cannot size a revised design as written.
- Rev 5 at `codex/x314-solver-review` @ 468db967d19a awaits independent review. Only the reviewer clears the hold. Fresh implementation and study reviews must precede any launch. Use current plans main for launcher and hold checks. Take X317, X325 and X326 before library PR and recheck overlap. A second outside change review is required before library merge.
- No active jobs or library PR. Pilot x314-pilot-a ended earlier, estimated USD 0.0685. Extension x314-ext-a ended at 16:41:14 UTC after 6,641 s, estimated USD 0.2398. Both VM and disk inventories empty for X314. Total estimated compute USD 0.3083 excluding storage and transfer. Cloud snapshots follow retention.
- Scratch: the operator deregistered the extension checkpoint worktree, but local automatic approval denied cleanup. An empty codex-x314-ext-ckpt directory and 13 private files under codex-x314-ext-transfer remain beside the plans clone. No retry after permission denial.
- Verified terminal receipt pilot-finished-20261224T163707089979952 and 12,808 files at plans `codex/x314-extend-ckpt` @ a153ba6c72fd45e33493bced597f86e3eceb52cf. Fixed searches and projections for the old solver do not size rev 5.
- See [extension results](extension-results.md) for D EY1 opposite-direction flagged ratios. Diagnose on the corrected solver with a newly reviewed declaration. Do not run the historical forecast.
- Isolated library `codex/x314-solver` from 2239d9229ed. No runtime verification yet. Resume from solver-scope.md and root-remedy.md. Require separate root implementation review and all numerical checks before using the solver. Keep original and objective-only comparisons and classify every affected registration. Do not apply the warning until solver issues are resolved.
- Static [recovery repeat](recovery-review-5.md) clean on `codex/x314-solver` @ 613d6582743. After outside clearance and fresh checks of both repos, start with [targeted Linux checks](solver-checks.md) as reviewed. Do not move the solver branch. Isolate documentation updates on `codex/x314-solver-docs` @ 37d99ae85a8.
- Review the [paired diagnostic map](probe-design.md) and [reader checks](probe-map-review.md) before selecting any probes. The [warning impact inventory](standing-crosswalk.md) is separate and provisional. Neither is a declaration or run authorization.
