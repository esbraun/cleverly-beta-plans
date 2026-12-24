# X314 progress

## Current state

Implementation after the clean [rev 2 review](plan-review-2.md). Library `codex/x314-sparse` @ 3a02210cf23 is pushed. No library PR, running study, scratch or decision for Eric.

- Exact checks. Single-worker pytest on tests/unit/test_influence_gateaux_drtmle.py passed all 54 tests. The six SD ratios equal 1 within 1e-12. Main-only calibration instead gives 1.010018, 0.884197 and 0.956069. The H1 counterexample confirms the variance drop. Ruff and diff checks passed.
- Next step. Finish the warning and consumer tests from plan sections 3 and 4. Verify the [evidence audit](evidence-audit.md), especially the D2 placebo assessment, then obtain independent implementation review.
- Keep the merge order in row.md. GCP only for studies and expensive work. Check slots and preview each wave. Design review precedes smoke and pilots.
