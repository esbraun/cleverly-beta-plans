# X314 route driver and reader repeat

Static review of the changes from 30133c8e95e5 to 200246fe1c79 against
[rev 2](route-availability.md) and library C 26a892ca2a3b. One major,
no blocker. Fix and repeat before smoke. The existing hold remains.
Capture implementation is separate. No code, tests or studies run.

## Major 1. A progress write can still discard failed attempts

In [the driver](route_driver.py) at lines 236-256, consider three completed
futures delivered in order of success, worker exception, success. If the
first progress print at line 254 raises `BrokenPipeError` or a full log
volume raises `OSError`, `drain` exits. The executor waits for workers on
shutdown but never inspects those remaining results. Only the first record
survives. The generic exit at lines 344-345 gives no key or cause for the
worker failure. Reopening that snapshot treats both other jobs as gaps.
Even an operator who diagnoses the log outage cannot recover the lost
worker failure from either channel.

Handle a failed progress write once, preserve the published record, mark
the interruption with its stage and key, cancel pending work and continue
draining without further progress writes. Extend the mixed batch control
with the order above and broken stdout. Require both successful records,
the worker failure marker, a failed collection and rejection on reopen.

## Checks

- Submission, worker, validation and publication exceptions now have
  separate stages, sanitized stderr and exclusive failure files. Even a
  truncated marker prevents resume. The synthetic controls cover ordinary
  mixed completion, publication failure and independent logging when a
  marker cannot be written. Preserve private stderr on every attempt.
- The collector and spawned workers check all six thread limits, including
  the setting inherited by C's tests package. Manifest copies and the
  changed-setting controls cover resume and conflicting ambient values.
- The reader checks the family names, membership, limits, support and
  omission codes. Both baseline comparisons retain an identity band under
  marginal withholding and count its loss and gain on distinct keys.
  Withheld marginal SE and CI remain unavailable. Unexplained omissions
  and a contrast missing from all three roles trigger shape defects.
- Full collection checks smoke completeness, shape and both directional
  losses before submission. The separate overlap check compares each
  repeated record. Pairing alone gives no clearance. Recorded review of
  warnings, omissions, refusals and baseline differences and an explicit
  full assignment remain required.
