# RELEASE-0.2.12 progress

## Current state

- State: prepared, holding for the gate (plan section 1). Waiting on X151 (thread "Finish
  sampling designs audit (X151)") and Eric's card on whether external audit rows X184-X306 hold
  the release (recommended: no).
- Branches: cleverly-tmle `claude/project-thread-skbxl2` (version 0.2.12, draft notes,
  releases.md); plans `claude/project-thread-skbxl2` (this row).
- Open PRs: this plans PR only. No release PR until the gate holds.
- Running jobs: none.
- Next step: dry-run `nox -s docs` and notebooks at current main; then wait for X151's close.

## Log

- 2026-12-20: row opened; plan rev 1; notes drafted from #1155-#1230. Fixed `tools/plans.py`
  bump_ids, which bumped the first "row order <n>" in TRACKER prose instead of the IDs line.
