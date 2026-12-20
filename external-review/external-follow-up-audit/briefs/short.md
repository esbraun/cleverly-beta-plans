# Independent calibration pilot and short follow-ups

Use [the launcher](../../../guide/study-vm.md) per [handoff](../handoff.md) for two dedicated
eight-vCPU, 32 GiB workers. Reserve two hours each including setup and transfer.
Run from the clean sparse audit checkout at the pushed SHA containing this file.
The locked Python 3.13 source pin is e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.
No library edits or registered studies. GCP is required to leave the desktop free.

1. `bash briefs/short.sh gpilot "$sha"`. Independent Astra 6.3 medium design review
   held v1. It approved the nine-cell [pilot v2](G-pilot-v2.md) at d3bacc4199
   after checking actual intervention counts, bootstrap identity, incomplete stages,
   survival thresholds and diagnostic fields. Preserve any check discrepancy as a
   probe issue until examined. No production approval or statistical verdict.
   One fresh process per cell, serial, 23.5 minutes total outer watchdogs.
2. `bash briefs/short.sh seams "$sha"`. Short deterministic checks serially.
   The existing [H2 probe](../probes/H2/continuation_ties.py) uses seed 1219,
   n=600, one jump cause per time, a 256 MiB fit limit and a stop before
   allocations above 32 MiB in the tapped routine. Measure J=2,6,10,18,24,
   up to 150 seconds each. Expect at most one nonzero subset per event or
   a guard. A stopped request measures requested bytes only. No OOM experiment.
   [B6](../probes/B6/program_dose.py) runs the fixed 800 rows, seed 61219,
   once with a four-minute limit. Check distinct program and dose targets
   per [B6 continuation](../B6-continuation.md), point and band labels and
   post-fit results. [R](../probes/R/continuation_routes.py) captures the
   missing transcript on Linux, separately from the original Windows notes.
   Allow three minutes for 15 retention, tilt and stratum checks with their
   internal expectations and controls. No simulation conclusions.

The coordinator supervises these short pilots. Use GNU time from the distribution
package if absent on the base image. Preserve all thread limits and the 3 GiB
stop. Inspect live processes and snapshots with foreground polling every few
minutes until terminal. Do not end mid-run. Save a checksum-protected snapshot
per cell including errors and status, retain partial results, and push each
verified checkpoint to external/follow-up-audit-2026-12-19. Output stems in
runs/seams and runs/G-pilot-v2 use the cell names. B6 and R stdout is plain text
despite the common .jsonl suffix. Replace private worker home prefixes before
transfer. On interruption reconcile completed snapshots and partials before
assigning unstarted cells only. Verify the library remains clean, remove the
workers after backup and confirm there are no residual disks.
