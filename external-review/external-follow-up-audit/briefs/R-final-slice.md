# R fixed-input replay for X173 through X183

Audit `cleverly-tmle` at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
Use the [ledger](../R-final-slice.md) for the earlier IDs, sources and controls.
One clean GCP audit worker. The two-hour cap includes setup, acquisition and uploads.
Run serially. No timing ladder, coverage or power study, registered run, test suite
or library edit. The ten draws per refutation call are internal to that API. Read
the verdict gate only.

## Assignment

The coordinator supplies the approved full plans SHA as `REV`. From
`external-review/external-follow-up-audit` of the detached checkout run

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 64
bash briefs/short.sh finalslice-all "$REV" bands,gamma,tips,cache,units,propensity,missing,walk,clusters,assessment
```

Use [short.sh](short.sh) with its locked Python 3.13 dev environment, Linux,
GNU time and timeout, /proc, setsid, single-thread caps, and private uploads.
Read access to both Git origins is required. The [dispatcher](../probes/R/final_slice.sh)
fetches four plans commits by SHA. It reads retained evidence at REV and selected
library files via `git show` at the pin. Keep the checkout sparse. The
[driver](../probes/R/final_slice.py) verifies raw Git blob IDs before reading
each source. Stop on acquisition errors. Never substitute an input. No packages or
other checkouts are needed.

| task | seconds cap | rows | seed and expected record inventory |
| --- | ---: | ---: | --- |
| bands | 480 | 1,000 and 400 | Frame 173960001, fit 1, refute 3. Nine p06 cases, five prose and variant cases, one gate mutation. Check the final error list. |
| gamma | 900 | 8,000 | Frame and fit 0. Three historical grids and one threshold pair. Seven rows with readings, tables and summaries. |
| tips | 600 | 3,000 | Frame 3, fit 0. Two tilt tables, point and CI roots, explicit null controls and facade. |
| cache | 300 | 1,000 | Frame 1, noise and fit 0, refute 21. Array and Series pairs and three in-place readings. |
| units | 480 | 2,000 and 500 | Frame 3, fit 0. Four historical scripts with 3, 6, 3 and 2 scales. Two additional sets of six with fixed bounds. |
| propensity | 300 | 4,000 | Frame 0, fit 1. Eight settings by two split choices. |
| missing | 300 | 2,000 | Frame and fit 0. Four settings by two split choices. |
| walk | 420 | 1,200 | Frame 11, fit 7. Three walks with all node verdicts and support reasons. |
| clusters | 360 | 36 to 3,990 | Frame and fit 0. Both size vectors, two controls and two variants. |
| assessment | 420 | 4,000 for fits | Frame and fit 0. Five direct support calls and two external-score fits. |

Cell caps total 4,560 seconds. Allow seconds to minutes per cell, with no pilot
timing. The dispatcher checks elapsed shell time before acquisition and again
before launch, reserving at least 180 seconds past each cap before 6,750 seconds.
Keep the overall lease deadline even if a fetch or upload stalls. The supervisor
requires 3 GiB available memory before each cell and checks every quarter second.
Do not extend limits.

## Checkpoints

Keep the session active with foreground polling every few minutes through completion.
The supervisor uploads the environment first. Each `one` saves
`runs/R-final-slice/<task>.{jsonl,status,stderr,time}` in a separate
`finalslice-<task>` snapshot. The jsonl file contains text. Inspect stderr, status,
expected records and the trailing `finished <task>`. Archived scripts can print
exceptions with status zero. Keep failures and partial cases, including memory
status 77 and timeout or kill statuses 124 or 137. Exit 75 indicates prior output
or insufficient time. A failed control, missing record or other gate can leave a
case inconclusive.

On restart, reconcile the worker, partials and verified uploads with the coordinator.
Resume only unstarted tasks on a clean worker with a fresh suffix such as
`finalslice-rest1`, the same REV and an explicit comma list of those IDs.
Do not repeat cells to change a result, change seeds or settings, make Git writes
or interpret results. The coordinator verifies and pushes checkpoints, handles
cleanup and assigns interpretation.
