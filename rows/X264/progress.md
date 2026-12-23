# X264

## Current state

- State: Plan reviewed. Fixed reproduction dispatched. The PJ1 and LJ1 rows describe classifiers but omit the ratio route from their eligibility checks. Library issue #1268 closed.
- Branches: plans `audit/x264-review` @ 2a155ace1fb2 (rev 2). Library and trace base refreshed to ba22c730a5d. The band verdict path is unchanged. No library changes yet.
- Open PRs: Plans #2080, #2085 and #2099 merged. No library PR.
- Running jobs: Runner on GCP with a two-hour deletion limit after two launch attempts created no VM or disk. Run the unchanged fixed regression probe in external-review/external-follow-up-audit/probes/G/density_review.py at plans 491a792b7933 (same blob on main) against the library base. Estimated three minutes of refits. Checkpoints to `audit/x264-traces` under rows/X264/evidence. These traces check verdict routing only.
- Scratch: Projects/efa-22p and Projects/efa-22t worktrees and ~/x264-trace.
- Open decisions: None.
- Next step: Compare the eight fixed reports with their refit routes. Implement the reviewed rev 2 after confirming the base trace.
