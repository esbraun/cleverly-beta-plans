# R X164-F5 · q05 replay and numeric-bound diagnostic

**Hold for independent review and explicit coordinator release.** This
separate assignment follows X165 review. Eight disjoint ranges, one
fresh VM per range. Default to **one X164 VM at a time**. Only the
coordinator can assign a second concurrent one, within the overall
three-VM audit quota. No automatic follow-on, rerun, pilot extension,
128k study or registered regeneration.

Use the full approved production plans SHA REV for every range, with
library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` read-only.
[Pilot results and scope decision](../R-long-sampling-results.md),
[declaration](../R-long-sampling.md), [fit code](../probes/R/long_sampling.py)
at pilot `9a2998a7e749f1e996e971a58821367f5ae463e3` (Git blob
`bfb42743442f0d096e0ca3a26e24571dd2324cf3`). The driver imports only
the declared fit, simulation and truth functions, never the pilot entry
point or any archived study. It rechecks the pilot driver, verifier
deposit, supervisor, current plans sources and matching runtime before
each command. [Panel driver](../probes/R/long_sampling_panel.py),
[worker](../probes/R/long_sampling_panel_worker.py),
[common binding](../probes/R/long_sampling_worker.py),
[transport](../probes/R/long_sampling_transport.py) and
[supervisor](R_worker.py).

## Estimator and controls

All 320 pilot horizon-five parameters read experimental. The five-node
key misses the three-node rows. Measure the historical effect of the
bound and the change in interval availability. No eligible primary
coverage alarm is anticipated. If a supported label appears, preserve
it and hold interpretation for review. Do not change the original
question into one about three decisions.

Use exactly the A1 law, learners, independent enumeration and quadrature
in the declaration. The sample and fit seeds are identical. Per seed
pair LTMLE and SDR with one and five folds and three arms each. Preserve
Y5 means under always and never and their difference in that order.
All comparisons use the same frame and split within a method and fold.
The driver re-generates the identical frame for each arm, checking equal
follower records. A refusal remains an observed outcome.

| stream | n | frame seeds | bounds | chunks × frames | fits |
| --- | ---: | --- | --- | ---: | ---: |
| q05 | 32,000 | 220000…220799 | omitted auto, (.01,1), (1e−6,1) | 800 × 1 | 9,600 |
| twin | 8,000 | 30300000…30302999 | omitted auto, (.01,1), numeric resolved auto pair | 1,000 × 3 | 36,000 |

The twin lower bound equals min(.01,5/(√n log n)). Require exact equality
in the estimate and diagnostic SE and limits between auto and its
numeric twin. Check clipping, influence concentration and inherited
withholding by target independently. T1 applies to both bound sources
and T2 only to auto. Log unexpected labels, warning gaps, mismatches,
small-bound clipping and refusals for review. Inspect T2-only changes
in issuance. The 32k small arm needs no clipping to serve as the
nonbinding comparison. No statistical conclusions from individual
chunks, unfinished ranges or a zero exit alone.

## Dispatch

The coordinator checks the assignment ledger before every launch.
Start in `external-review/external-follow-up-audit` at the clean detached
REV on an unused private GCP 8-vCPU, 32-GiB worker. Two-hour reservation
including setup and cleanup. Check `test "$(git rev-parse HEAD)" = "$REV"`
and run exactly the **one** line assigned to this VM. Range endpoints
are exclusive chunk indexes. Use q05-a first for transport and throughput
inspection. The inventory is frozen and the ledger must prohibit range reuse.

| range | command |
| --- | --- |
| q05-a | `bash briefs/short.sh rmain-x164-q05-a "$REV" 6600 100 q05:0:200` |
| q05-b | `bash briefs/short.sh rmain-x164-q05-b "$REV" 6600 100 q05:200:400` |
| q05-c | `bash briefs/short.sh rmain-x164-q05-c "$REV" 6600 100 q05:400:600` |
| q05-d | `bash briefs/short.sh rmain-x164-q05-d "$REV" 6600 100 q05:600:800` |
| twin-a | `bash briefs/short.sh rmain-x164-twin-a "$REV" 6600 100 twin:0:250` |
| twin-b | `bash briefs/short.sh rmain-x164-twin-b "$REV" 6600 100 twin:250:500` |
| twin-c | `bash briefs/short.sh rmain-x164-twin-c "$REV" 6600 100 twin:500:750` |
| twin-d | `bash briefs/short.sh rmain-x164-twin-d "$REV" 6600 100 twin:750:1000` |

`short.sh` installs the locked dev and study extras for Python 3.13,
limits native pools to one thread, takes the environment snapshot and
passes its private per-host destination as R_DEST. The dispatch calls
`exec "$py" -B -u probes/R/long_sampling_panel_worker.py "$root" "$SECONDS" "$@"`.
No extra sparse paths. No restore or alternate ranges on these jobs.

The serial pilot extrapolation including 50% reserve is 31,000 worker
seconds for q05 and 39,317 for twin. A full 100-chunk window projects
at 15 waves × 38.76 s for q05 or 15 × 39.32 s for twin, about 10 min
before throughput adjustment and setup. Each worker has at most seven
fit subprocesses, two windows for q05 or three for twin. Fit cap 1,500 s
per window, independent verify cap 120 s. Supervisor checks elapsed
reservation, 8 GiB free before commands and 3 GiB while running, polling
every half second and recording process-group peak KiB. Budget 10.63 GiB
for seven processes with reserve, plus supervisor, OS and transfer.
Record actual times, peak and transport costs for the next assignment.
Hold on any failure, timeout, memory stop, pending chunk or leftover group.

## Checkpoint and recovery

Expect immutable `runs/R-long-x164/main/<cell>/<five-digit-index>.json.gz`
records and `runs/R-long-x164/logs/<job>/` logs. The exact attempt order
is seed, method (LTMLE, SDR), folds (1,5), then arm (auto, old, small
or explicit). Each started attempt enters a pending journal before the
fit, followed by its result. Publish complete verified chunks by exclusive
link. Reread every range on a fresh verifier. Compare all digests and
the full seed manifest after all workers. Each verify log should have
one inspection and one digest per chunk and a complete event. Require
2,400 attempts per q05 worker and 9,000 per twin worker. Keep partial
and flagged records. No cell summary is requested from a partial worker.

Check environment upload before progress. The supervisor uploads
immutable private archives and checksum sidecars about every 40 s
during work and after each command. The coordinator verifies checksums,
contents and complete IDs, then commits and pushes each checkpoint as
it arrives, including partials. Keep the session active with foreground
sleep-and-check polling every few minutes through completion. Never end
the turn while a job runs. Require zero exit, `finished <job>`, verified
independent backups and no surviving processes before deleting a VM
and disk.

After any interruption reconcile the worker, private spool, emergency
journal, inflight archives, verified chunks and assignment ledger. Keep
the worker if a backup failed. Never repeat an interrupted, failed,
completed or ambiguous attempt. An abrupt loss may leave IDs unresolved.
Only a separately reviewed recovery can resume provably unstarted IDs.
No changes to design, seeds, thresholds, code, artifacts or allocation.

## Handoff for readout

Return raw outputs, warnings, inspection flags, timings and digests only.
The auditor reconciles all 1,800 chunks, 3,800 distinct frames and
45,600 attempts before interpretation. Preserve the original first
400 five-fold LTMLE observations separately as a fidelity slice. Give
counts only on that slice. No coverage number below 500 observations
on any individual denominator, including diagnostics, experimental
intervals, warning strata and paired common subsets. No supported alarm
without at least 500 supported issued intervals on that exact target
and no clearance below 1,600. Never pool estimators or folds.

Retain the declaration's descriptive coverage, SE ratio, bias and RMSE
comparisons and controls, especially old versus small plug-in SE ratio
on never at 32k and paired twin issuance at 8k. Use the predeclared
whole-frame bootstrap with 10,000 draws and seed base + 2,000,000
(base 220000 or 30300000). Reapply selection masks on each resample.
Use exact binomial limits and stated MCSEs. Never count a withheld
diagnostic as an issued interval. No confirmation is authorized here.
Any future inferential change requires a new reviewed design.
