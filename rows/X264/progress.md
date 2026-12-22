# X264

## Current state

- State: Reproduction and plan. The PJ1 and LJ1 rows describe classifiers but omit the ratio route from their eligibility checks. X218 owns library issue #1268.
- Branches: plans `audit/x264` @ 491a792b7933 (claim). Library base bd9cb302d16. No library changes yet.
- Open PRs: plans #2080, plans-check queued. No library PR.
- Running jobs: No VM started. Runner waiting for a free GCP slot to run the unchanged fixed regression probe in external-review/external-follow-up-audit/probes/G/density_review.py at plans 491a792b7933 against the library base. One Spot VM, two hours reserved at launch, estimated three minutes of refits. Checkpoints to `audit/x264-traces` under rows/X264/evidence. These traces check verdict routing only.
- Scratch: Projects/efa-22p and Projects/efa-22t worktrees and ~/x264-trace.
- Open decisions: None.
- Next step: Review the plan independently and compare the eight fixed reports with their refit routes. Hold library changes until the plan clears review and lands.
