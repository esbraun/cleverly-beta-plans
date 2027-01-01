# X414 — Ready for review, blocked for build

**X413 must switch on caution display first.** Its plan assigns private readers to X414 but leaves one public decision unresolved. At 10 equal clusters the old in-sample ATE clears 9 and an arm misses 15. Both fall below the new caution threshold of 20. If the exported status still distinguishes them, hold the point-floor cut for the owner. **Google paired replay is pending** until the integrated candidate exists.

## Rule

Replace each private reader with its exact decision inputs before removing the classifier. Reconstruct historical point floors from the two committed tables and preserve all 628 effective longitudinal floors. Require identical public results and a destination for every failure before deletion.

## Findings

- Users should see the same numbers, intervals, cautions, refusals and warnings as after X413, with corrected evidence pages. On BASE 12/12 ordinary binary fits carried the old label and warning. The first gave 0.165 [0.083, 0.244].
- Losing the field downgraded two licensed tilt readings. Three columns and 34 events kept the measured licence, 33.99 lost it. All 100 injected mismatches affected repeat acceptance, replay and cache identity. Bare raise deletion lowered 17 floors, at worst 40 to 8.
- All 121 historical point keys matched. Across 253 studies the floor substitution changed zero red records. The audit matched 1,072 published failures plus one accepted exception and caught three omissions in controls. Dry pages tested the transfer format only.
- No registered reruns or new studies, 0 study CPU-hours. Three timed snapshots project 1.41 CPU-hours for Google before overhead. This is a planning estimate.
- Keep the panel raises in runtime inputs. Hold the unsupported 0.944 endpoint. I could verify 0.929 only for that unregistered claim. Archived scopes and the X396 plan were unavailable, so the precise X222 attribution remains provisional. The lean checkout prevented raw-draw recomputation. The census includes candidates, and the replacement predicates and full paired replay remain unproved.

## Execution

The original shell ended during setup. I restored both pinned checkouts in one replacement shell. No library edits, commits or pushes. Network destinations were GitHub for the two repositories and Python package distribution through uv. No web search.

| Command or check | Last result |
| --- | --- |
| date -u at start | Fri Jan 1 22:31:43 UTC 2027 |
| git clone --filter=blob:none --no-checkout for both repositories, sparse-checkout set --no-cone and checkout --detach | library 4faa773c8, plans 8a9c84e84 |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | wcwidth==0.9.4 |
| Python import check | cleverly resolved to the pinned source tree |
| python readers.py | 40 [0, 0] |
| python oracle.py | lost 17, maximum drop 32 |
| python census.py | 76 source, 157 unit, 15 study and 6 other direct files |
| python evidence.py with dry destinations | 253 studies, 496468 rows, 121 floors, moved 0, controls 3, 69.49 CPU seconds |
| python replay.py with shard 253 of 653 | completed 1 |
| git status --short | library clean, seven new row files |
| date -u at end | Fri Jan  1 22:52:15 UTC 2027 |

