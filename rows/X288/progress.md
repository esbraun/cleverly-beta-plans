# X288
## Current state

- State. library #1296 retesting after conflict resolution. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 55c38b040a5.
- Open PRs. Library #1296 failed on 55c38b040a5. Resolve reported conflict by retaining both tiers.py entries.
- Running jobs. GCP targeted checks on codex/x288-remediation at 9ef27e0c769, one-hour Spot limit. No local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Check GCP results and regenerated notebook on codex/x288-remediation before updating the PR.

The reviewed correction 43f07b70b4e and paragraph split 9ef5743a59b now include main e4fbbc29054.
Verify test_design_width, summaries, band family and mapping, test tiers, prose, docs and all three
affected tutorials. Push the generated schedules-and-intensity notebook to the remediation branch,
then fast-forward codex/x288-family after verification.
