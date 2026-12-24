# X288
## Current state

- State. library #1296 CI running after remediation. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 0e523af13a4.
- Open PRs. Library #1296 mergeable, CI run 51496991717 in progress.
- Running jobs. GitHub CI only. Verified deletion of both X288 Spot instances, disks and artifact prefixes. No local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Verify green jobs, merge and check main before archival.

GCP checks after resolving the tier conflict with main kept both entries. Python 3.11
passed 3,945 targeted tests. The final generated schedules notebook has one warning, clean
provenance at cc33fcf9163, and blob 7927132bdd054d4ed5d26d166e03e5d442589481.
All 30 runtime and artifact tests for the three notebooks passed, including slow refits.
Ruff, mypy, prose, docs build and final docs impact passed. See review-retest.md.
The remediation branch was fast-forwarded into the library PR.
