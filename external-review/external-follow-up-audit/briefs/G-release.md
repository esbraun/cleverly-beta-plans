# G production release procedure

Astra 6.3 medium reviewed the [implementation and declaration](G-main.md)
at 5b0e956897 against the pin and nine pilot records. Release indices 0–6
only. Inspect all 63 records, controls, memory, wall time, exits and versions
before releasing further ranges. No changes to seeds, gates, inputs or counts.

The coordinator follows [the operator guide](../../../guide/study-vm.md).
User requires GCP. Preview two independent eight-vCPU workers. Reserve two
hours for gn, three for gs including setup and transfer. Start once from
the clean audit checkout at the pushed SHA containing this file.

* `bash briefs/short.sh gn "$sha"` for all non-survival cells.
* `bash briefs/short.sh gs "$sha"` for survival.

[Group supervisor](G-group.sh) executes the frozen commands on shards 0–6,
records aggregate RSS in KiB and stops below 3 GiB available. A hold marker
blocks new assignments after a sibling fails. Keep all partial outcomes.
After the initial range, wait up to 15 minutes for the coordinator's
`touch "$HOME/released"` on each worker only after verifying both groups
and remaining time. Keep Sol 6.2 active with foreground polling every few
minutes. Never end mid-run. The coordinator verifies checksums, paths,
identities, stages and status in each incremental two-minute and range-end
snapshot, commits and pushes each to external/follow-up-audit-2026-12-19.
Inspect live processes, all private snapshots and partials before any resume.
Follow G-main recovery exactly. Record SHAs and unstarted ranges, verify a
clean pin and remove each worker and disk after backup.
