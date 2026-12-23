# X288
## Current state

- State. library PR #1296 under CI. Claim #2199 and reviewed plan #2202 merged.
- Branches. Library `codex/x288-family` @ 55c38b040a5.
- Open PRs. Library #1296 mergeable, CI pending.
- Running jobs. GitHub PR CI only. GCP VM deleted and verified zero matching instances, disks and artifact prefixes. No local queue.
- Open decisions. None for Eric. No study inputs or estimates change.
- Next step. Check every head job and merge when green. Verify main and close X288.

Five expanded-family cases failed as expected at 932f116cd30 and passed at 109c1d350d5.
The 13-module GCP run had 5,950 passes and two failures. Both resolved. The filter test now
patches the module directly. Restoring canonical row files let the band-scale identity pass.
After the note fix the weighted test now requires all distinct detail and exactly one opening
removed. All 3,876 tests across the three affected modules passed at 55c38b040a5.
Both notebooks regenerated and both slow runtime checks passed, including the refreshed MSM
rerun. Ruff, mypy, prose, nox docs and final docs impact passed. See the three implementation
reviews and review-docs.md. No study results changed.
