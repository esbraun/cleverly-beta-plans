# X314 frozen trace design and operations review

**No blocker or major for the three diagnostic traces. Two minor clarifications before dispatch. The hold stays.** Static review of [the brief](trace-brief.md) and [observer](trace_frozen.py) at plans 579a6f0ffbaf. No tests, reconstruction, fits, cloud operations or transfer performed.

## Design

I checked the three archived records at 11b74042d4ff. All are pilot S at 8,000. The draw and fold seeds agree with the [observer review](trace-review.md). In order 7, 35, 44 there are 27, 36, 26 treated among 5,600 low-stratum observations, with 4, 4, 5 outer updates and stalled exits. These are selected failures from [finding 1](independent-plan-review-2.md). There is a populated region and an actual trajectory to inspect on every key. No replication, power, size ladder, comparator or inferential gate applies. These traces cannot estimate failure frequency or validate a fix.

I compared library b8036ff0f3dc and e8935ffeb594. The latter supplies the sample to the same ordinary fit. The generator, targeting and mechanism code and dependency lock agree. The one-sided interval restriction at level .5 does not affect these reports. The observer draws once per key and disables the extra bypass fit, including for key 7. The harness still computes the two original target records internally for identity checks. Keep them confined to that purpose. The pinned digest, split counts, target records, scores, exit, convergence and rounds guard against mismatches. Only summary agreement is verifiable from the archive.

The bounded input, clipped plain proposal and returned update permit locating displacement at solve boundaries, including a cumulative excursion over several accepted updates. Distinguish a proposed crossing from an accepted one. Neither the root's internal trajectory nor the cause of an alternative solution follows from these measurements. The separate [acceptance design](frozen-acceptance.md) remains out of scope.

## Operations

The referenced forecast blocks define the label-dependent wave, checked native calls, inventory, readiness, ownership and deletion. Use only the named blocks. The fresh-main and path checks, explicit outside clearance, repeated checks before each key, one reserved slot and two-hour estimate are coherent. The launcher also checks the hold. No dispatch while held or on the strength of this review.

The VM places the observer under the correct Git root and fetches both plans objects. A fresh directory per key, isolated interpreter, thread limits and conditional wait loop are consistent with the helper. Only exit 10 advances to the completion marker and digest. Independent SHA256, fresh destination and key and pin checks precede the next fit. Preserve partials privately. No rerun, substitution or public upload.

## Minor clarifications

1. In the operator section specify that each PowerShell block runs as a single script block with terminating errors, including on reconnect. Pasting separate statements interactively can continue after a thrown error. Restore the private attempt state and repeat verification before marking it complete.
2. In private transfer and cleanup, spell out recovery after an interrupted SCP. The existing destination guard correctly rejects a partial file. Verify any existing copy against the independent VM digest and contents, or preserve it and use a new private destination for transfer of the same completed file only. Keep verification false until all available completed outputs are secured. Never repeat a fit to recover a transfer.

## Response

| Minor | Adoption |
| --- | --- |
| 1 | Operator requires a single terminating script block and restored attempt state. |
| 2 | Transfer recovery preserves partials and verifies every completed trace before cleanup. |
