# X314 smoke VM operations review

Static review of [VM](route-smoke-vm.md) and [operator](route-smoke-brief.md)
at 5be0b0ad88ad against the [declaration](route-availability.md),
[study guide](../../guide/studies.md), [VM guide](../../guide/study-vm.md)
and reader b5444a071bd6. No execution, dispatch or clearance. Hold remains.

## Findings

1. **Major. Verify transport even for rejected evidence.** Operator lines
   170–201 stop on failed log transfer, require a clean audit and exclude
   stopped and unknown states before checking either digest. A truncated
   failure marker is enough to take this path. The VM uploads before audit,
   but the operator then has no mechanical verification for that backup
   before deletion (line 338). Compare receipt, exact checksum sidecar and
   downloaded archive SHA-256 immediately after each download, independently
   of log transfer, state and audit. Keep rejected bytes private, block
   staging and resume, and reconcile missing receipts before cleanup.
2. **Major. Document placement and timing before assignment.** The two-hour
   reservation (line 84) gives no measured basis, expected time to push or
   reason for Google placement. Cite the applicable placement instruction
   and existing comparable measurement, include setup and transfer, and
   specify first-check re-estimation if projected completion is over 50%
   late. Keep the same platform for started work. No additional timing
   fits under the hold.

## Checks

- Independent detached reader and three library roots, locked environments,
  patch, source and dependency checks, all six limits, fresh main gate and
  outside output agree with the driver. One locked collector schedules
  nine kinds at indices 0 and 1 for each of R, D and C, 54 keys total.
- The wrapper creates done only after success. The two-minute foreground
  wait maps 0/10/11 to running/finished/stopped and treats other codes as
  unknown. Operator pushes after each observation keep credentials off the
  VM. Counts alone never serve as exit evidence.
- Atomic published files, cumulative copies, separate stderr, terminal
  receipts and prior-role checks support interruption recovery. A failed
  publication may leave only stderr. Never clear markers or retry on a
  missing acknowledgement. A verified 57-file handoff still needs the
  separate report and row review. No full run follows.
