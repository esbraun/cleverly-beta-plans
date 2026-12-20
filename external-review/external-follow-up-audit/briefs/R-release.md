# R main worker release procedure

Proposed mechanical wrapper for [the reviewed main declaration](R-primary-main.md).
This file grants no launch or confirmation authorization. Freeze a single plans commit
for the main work, the entire recovery chain and summary. The trial code and its settings
come from that commit. The library stays at
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. These instructions cover main only.
The pilot, confirmation decisions and preregistration stay separate.

## Before dispatch

Use the coordinator's [VM procedure](../../../guide/study-vm.md) and release decision.
Only the approved operator uses the launcher. Retain the locked Python 3.13 environment,
native threads set to one and seven study processes. Use one fresh worker and attempt
label per assignment. Record all reservations including setup, elapsed preflight, uploads
and final verification. Keep worker identities, bucket names, transfer output, temporary
directories and raw stderr private. Publish sanitized study logs and approved outputs only.

Run both implementation checks on the pinned source environment and record successful
exit codes before study dispatch. The [study smoke](../probes/R/primary_smoke.py) uses
synthetic values. The [wrapper smoke](R-smoke.sh) uses a temporary fake driver, an
isolated fake upload command and shortened supervisor clocks. It takes system python3
or the interpreter named by PY. It cannot test actual storage credentials, networks,
IAM or Spot termination. No study fits run in either smoke.

```bash
python -B probes/R/primary_smoke.py "$AUDIT_SHA"
bash briefs/R-smoke.sh
```

The final lines must read `PASS implementation smoke only` and
`PASS R wrapper smoke only`. The latter has seven PASS lines covering assignment and
reservation checks, watchdog operation, delayed and failed transfers, verification,
recovery, signal handling and the local archive produced during a simulated outage.

## Assignment

From the audit directory of a clean checkout at the full AUDIT_SHA, the coordinator uses
`bash briefs/short.sh rmain-ATTEMPT "$AUDIT_SHA" LIMIT_SECONDS STEP CELL...`.
Here ATTEMPT is a unique lowercase alphanumeric or hyphenated suffix. LIMIT_SECONDS
is the actual reserved limit from 3,600 to 43,200 seconds and STEP is a positive
maximum of 100 chunks per command. Each chunk contains exactly 50 attempts. Match
the reviewed assignments to the table in the main declaration. The supervisor rejects
bad names, bounds and repeated cells anywhere in the assignment before fitting.

| token example | action |
| --- | --- |
| `rare` | All 700 chunks in windows of up to STEP, each followed by read-only verification, then full summary |
| `rare:100:200` | Only chunk indices 100 through 199, with verification and no partial summary |
| `rare:summary` | Verify a restored complete cell and run its summary without fitting |

Reserve enough time for the predicted work plus supervision. Use the operator's reservation
for the entire VM lifetime and account for boot time before invoking the wrapper.
The wrapper counts the shell's elapsed setup time against LIMIT_SECONDS. Admission
requires 3,660 seconds remaining for a fit window with verification, or 4,350 when the
last window includes summary. A standalone verification needs 270 seconds remaining
and a standalone summary 750. Recheck before each command. Exit 75 means the next
command could not safely start. Recover on a new attempt with adequate reservation.

## Supervision and output

[R-windows.sh](R-windows.sh) replaces the shell with [R_worker.py](R_worker.py),
using the interpreter and private destination from short.sh. Each command and each
transfer has a separate process group. The supervisor checks memory, elapsed time,
stderr and the transfer every half second. It prints publication counts every 12 seconds.
Require 8 GiB available on admission and stop below 3 GiB during a command. Fits
have 3,300 seconds, verification 120 and summary 600 under the same supervision.
A process-group RSS log is for operational monitoring only.

The supervisor starts live snapshots every 40 seconds and at command end. Packing,
checksumming and transfer share a 28-second watchdog. Mark chunks sent only after
successful exit of the uploader. A slow transfer leaves the supervisor free to stop
the worker. Initial boot and the environment record belong to short.sh. Maintain
foreground operator monitoring and report any interruption. Verify downloads and
push partial checkpoints to the separate output branch during execution.

* Private parts sit under the worker destination with names of the form
  `r-CELL-START-SEQ-PHASE-rmain-ATTEMPT`. Verification and restore add a role
  after START. Summary uses CELL-summary. Each part has a .tgz and .sha256 and
  requires generation zero on upload. Never reuse a destination or overwrite a part.
* Published chunks keep their canonical paths under `runs/R-primary-main/main/CELL`.
  Logs live in `runs/R-primary-main/logs/rmain-ATTEMPT` with separate .stderr,
  .status and .log or .jsonl files. Inflight copies use the part name. The terminal
  command status records the driver result or the interruption code. A separate
  supervisor.status records a failed attempt even if the driver itself returned zero.
  A zero driver status alone never releases a failed assignment.
* Failure, timeout, TERM, INT or HUP stops both process groups and attempts an independent
  emergency upload of outstanding chunks, pending files, current logs and statuses.
  Inspect the emergency packet before recovery. If storage is unavailable the private
  `$HOME/snapshots-rmain-ATTEMPT` spool holds local archives, checksums and transport
  diagnostics. Recover while the worker still exists. Abrupt VM loss, SIGKILL, disk
  exhaustion or persistent transfer failure can prevent preservation. Never assume
  the emergency upload succeeded. Escalate immediately if the 120-second limit on
  unsaved work is at risk.

## Resume after interruption

1. Verify the archive checksums against the operator's private snapshots. Inspect
   every generation and any interrupted worker before consolidating. Reject conflicting
   duplicates. Reconcile every pending file on the worker by the main declaration's
   single-chunk verification procedure. Do not feed the restore hook a pending file,
   failed transfer, log or archive.
2. Stage verified completed chunks only in a fresh private absolute directory outside
   the checkout. Use flat names such as `rare-00100.json.gz`, each with the original
   gzip bytes. Supply a plain ASCII SHA256SUMS with one lowercase SHA-256 digest,
   two spaces and one such basename per line. The coordinator independently pins
   the SHA-256 of this manifest. Never infer the trusted digest from the worker's
   received copy. Include all completed chunks in the assigned ranges. A summary-only
   assignment requires the full cell. Leave the restore variables unset for fresh work.
3. On the new attempt, export `R_RESTORE` as the absolute staging directory and
   `R_RESTORE_SHA256` as the pinned manifest digest before calling short.sh on the
   same clean code commit. Keep logs and the output root absent from the checkout.
   The wrapper verifies the manifest, file digests, names, sizes of index ranges and
   absence of extra files. It copies into new paths with exclusive creation and
   verifies each copy. Then the unchanged driver runs supervised `--verify` over
   every contiguous restored range before any fitting. This validates pins, Python
   and package versions, thread settings, chunk metadata, schema and exact rep/key
   sequence. Any mismatch halts the attempt.
4. Repeat only the assigned full cell or exact half-open chunk range. The driver
   validates and skips preexisting chunks. Keep the earlier verified originals as
   the record for skipped work. Logs and new transfers use the fresh attempt
   label. After a split run, assemble verified chunks before `CELL:summary`.
   No cell can be repeated to change its result. Report all failures to the coordinator.
