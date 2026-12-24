# X314 progress

## Current state

Plan amendment under [outside review hold](independent-plan-review.md). No new VM, replacement, sizing, registration, library PR or release. X314 owns the solver diagnosis and warning redesign. No decision for Eric.

- Frozen pilot plans `codex/x314-pilot-ckpt` @ 11b74042d4ff, library `codex/x314-sparse` @ b8036ff0f3dc. The D/W [extension](extension-brief.md) at plans 966146db7188 used library `codex/x314-harness` @ e8935ffeb594. Preserve the earlier procedure as historical. The forecast on `codex/x314-predictive` @ fc4b3f216c0 cannot size a revised design as written.
- Rev 4 and responses at `codex/x314-extension-read` @ 0f799471d689 await independent review. Only the reviewer clears the hold. Fresh implementation and study reviews must precede any launch. Use current plans main for launcher and hold checks. Take X317, X325 and X326 before library PR and recheck overlap. A second outside change review is required before library merge.
- No active jobs or library PR. Pilot x314-pilot-a ended earlier, estimated USD 0.0685. Extension x314-ext-a ended at 16:41:14 UTC after 6,641 s, estimated USD 0.2398. Both VM and disk inventories empty for X314. Total estimated compute USD 0.3083 excluding storage and transfer. Cloud snapshots follow retention.
- Scratch: the operator deregistered the extension checkpoint worktree, but local automatic approval denied cleanup. An empty codex-x314-ext-ckpt directory and 13 private files under codex-x314-ext-transfer remain beside the plans clone. No retry after permission denial.
- Verified terminal receipt pilot-finished-20261224T163707089979952 and 12,808 files at plans `codex/x314-extend-ckpt` @ a153ba6c72fd45e33493bced597f86e3eceb52cf. Fixed searches and projections for the old solver do not size rev 4.
- See [extension results](extension-results.md) for D EY1 opposite-direction flagged ratios. Diagnose on the corrected solver with a newly reviewed declaration. Do not run the historical forecast.
- Internal plan repeat clean at a14e890b1a02. Start separate solver implementation in `codex/x314-solver` from library main 2239d9229ed (includes X317 #1309 and X325 #1308). No tests or studies under hold. Static checks and branch review only. Keep the historical predictive and warning pins unchanged.
