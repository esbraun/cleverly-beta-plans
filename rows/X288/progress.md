# X288
## Current state

- State. library #1296 CI remediation. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 55c38b040a5.
- Open PRs. Library #1296 at 55c38b040a5 failed. Fixes on codex/x288-remediation at 9ef5743a59b.
- Running jobs. Waiting for shared GCP capacity for one hour of testing and notebook regeneration. No local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Regenerate schedules-and-intensity on GCP and verify all three fixes, then push together.

Run 51416980728 finished with three causes. Both standard and full width summaries repeated
advice (review-ci.md, fix 43f07b70b4e). The prose test flagged a long paragraph despite
the prose command exiting zero (split at 9ef5743a59b). Both tutorial checks need the refreshed
estimate cell in schedules-and-intensity.ipynb. The six other old notes are longitudinal.
Keep the existing assertions. Verify both slow and regular tutorial tests and test_documentation_prose.
Earlier runs verified interventions, msm-projections and the paired family controls.
