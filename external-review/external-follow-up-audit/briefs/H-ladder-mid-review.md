# H scale review before L1 edge and joint assignments

This is read-only postprocessing under the [second assignment](H-ladder-2.md).
The [early release](../runs/H-ladder-2/release-early.jsonl) at plans
`0bc12a44e9e` approved light-wide and learn-mid only. Library pin
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Use the pushed plans SHA
including this brief, the [review script](../probes/H1/axis_mid.py), original
drivers, controls, pilot and early evidence and all 16 committed learn-mid
JSONL and status pairs. Record that SHA. Wait for the coordinator to reconcile
the middle assignment, including any partials. The L0 extension is independent.

## Execute once

On an approved remote Linux worker with eight available CPUs and 32 GiB,
use the same locked environment and [short.sh helper](short.sh) as for the
early review. No local processing. This can share a postprocessing allocation
after other jobs exit. Never compete with a timing cell. Allow 120 seconds
within the assignment. The earlier summary [took 0.34 s](../runs/H-ladder-2/release-early.time).
The helper applies its memory reserve, captures status and saves the checkpoint.
Run from the audit directory.

```bash
one h-mid runs/H-ladder-2/release-mid 120 probes/H1/axis_mid.py
test "$(cat runs/H-ladder-2/release-mid.status)" = 0
test ! -s runs/H-ladder-2/release-mid.stderr
test "$(wc -l < runs/H-ladder-2/release-mid.jsonl)" = 24
```

Expect one controls row, 16 middle outcomes, three comparisons, three
assignment records and final `done` at the pin. A successful summary can
include holds and stopped cells. An unexpected row, missing status, partial
or nonzero summary exit needs inspection. Preserve all output and notify the
coordinator. Never restart an experiment from this review. Poll in the
foreground through completion. The coordinator verifies the snapshot checksum,
members and contents, commits and pushes the checkpoint on the audit branch
and confirms cleanup after the assigned jobs finish. Keep transport details
private.

## Review before release

The script verifies actual middle cells against the original forecast for the
same family, size and learner. It rechecks the 24 early L1 measurements, the
control transcript and each completed middle cell's raw repeats, environment,
plan counts, design denominator and timing medians. `elapsed_ratio` compares
total measured seconds to forecast seconds. `rss_ratio` uses the larger of
the planning peak and the whole estimation process tree peak, divided by the
forecast peak. Values above one indicate underestimation. Aggregates compare
identical sets of completed cells only. Review stopped cells separately.
The ratios assess scheduling accuracy and carry no statistical verdict.

The [existing pricing function](../probes/H1/axis_release.py) reads verified
predecessors and uses the [original projections](../probes/H1/axis.py).
No cell is run and no eligibility rule changes.

- `learn-edge-n` covers 1M × 100 in all eight families. It uses 100k and
  300k rows at p = 100. `learn-edge-p` covers 100k × 1,000 in the same
  families, using p = 100 and 300 at n = 100k. Review each half separately.
- `learn-joint` covers point, long and surv. For 300k × 300, check both
  paths from observed 300k × 100 and 100k × 300 and use the larger projection.
  A pending 1M × 300 entry carries a scheduling allowance only, based on
  100k × 300. It still needs a completed 300k × 300 measurement on that route.
  A held predecessor blocks its successor even if a planning allowance
  appears in the report. Do not reserve an entirely blocked assignment.
- Check each projected stop against the 3,300 s and 3 GiB limits, and review
  any large underestimates before release. Use the original one-hour setup
  and transfer allowance and check `scenario_hours` against `brief_hours`
  as described in the [results note](../H-ladder-results.md#repricing-and-interpretation).
  Preserve the 3,500 s start margin and the separate dispatch deduction.
  A `wait` or incomplete record is never clearance. A budget is a forecast.

The coordinator obtains independent review and checks available spend,
capacity and live assignments before authorizing any next wave. Keep the
[existing supervisor](H-ladder-2.sh), assignment names and restart rules.
Exclude recorded and in-progress cells. This review grants no launch authority.
