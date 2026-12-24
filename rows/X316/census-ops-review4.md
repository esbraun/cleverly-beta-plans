# X316 G14 full census operator repeat review

**Hold for remediation and fresh review.** Two census-only should-fixes
remain in the new batch receipt path. O1 through O6 stay closed. No
declaration change, smoke repeat or launch follows from this review.

Static comparison from the previous review's draft blob
`97792821eb478b105c144124ac62c554011d1610` to plans
`1586ad9674a0e449e6f6f78c8cd8e3ecb02e0c8c`, unchanged at
`09bdbcceba2eb28af2431b8b6d6484473873398c`. The reviewed census blob is
`cc9154782ed8e12283fa845ffe6842e69370189c`. Incorporated smoke
`47f29eacd9fa2e7ff53c7f9eb356ad8aa325714c` and readout
`115faee84272e66988115c48b194e83ec4d19e7d` are pinned at plans
`6a4c0aec720a`. Accepted checkpoint `6719a962452d970e8d21dc0560bb7333ca057476`.
Library head `4332c5dfc7721a44a5da9f863219f77b1f2d248a`, base
`db5a9683934db995ba3cf55a94ab8915f22b5108`, replay
`b2f4682e2f092fb12d26601734a12f632f1bce7f` and recount
`1e23413a320e43f17133c04f6d0da55f58b670ac`. No Python, tests, probes,
fits, transfers of study data or cloud operations.

## Findings

* **O7 should-fix.** The receipt is described as streaming at lines
  440-448. Lines 269-301 and 562-611 perform a full scan of a gzip tar,
  then extract by shard and numeric ID using saved member offsets.
  Directory traversal order need not match that order. Each backward
  seek can require inflating from the beginning again. A valid 1,606-file
  receipt can therefore cost hundreds of archive passes inside the same
  900-second deadline. The two-ID smoke does not time this workload.
  Read each allowed unique regular member once in archive order into
  the fresh private directory using only the mapped paths and exclusive
  creation. Check the exact inventory, then verify headers and blocks
  in logical order from those local files. Require all checks before any
  staging. Keep partial extraction private on failure.
* **O8 should-fix.** Lines 570-589 and 629-648 pool all keys and string
  values without context and require review of every distinct string.
  Replay lines 169-205 and 251-260 emit six array digests for each of
  18 nodes per draw, or 172,800 digest occurrences per side before
  deduplication, plus input and other hashes. The four-minute typical
  receipt includes no mechanical way to distinguish these from free text.
  Give the operator a path-aware check for declared digest fields with
  exact lowercase hex length and counts, retaining the private full audit.
  Present all other keys and text with context for review, including
  warnings, failures, unexpected fields and paths. Never exempt arbitrary
  strings by appearance. Recheck time and free space for full receipts
  including this review, Git and acknowledgement. Keep the stop boundary.

## Other checks

The measured projection is 729.177 seconds over both longest indices.
Twice that rounds up to 24.4 minutes. Adding 60 minutes each for serial
work and overhead gives 144.4 minutes, within three hours at USD 0.39.
A separately assigned replacement brings the ceiling to USD 0.78 or
USD 1.04 with the reserved smoke allowance, before storage and transfers.
Four wave receipts are an estimate. Spaced completions can cause more.
The 1,200-second schedule plus 900-second deadline stays within an hour
on success. An overlapping early save can shorten the next budget.
Preserve STOP and reconcile late landings if the forecast fails.

The side cwd, isolated interpreter, absolute head driver, six residue
classes and header-based resume match replay lines 584-610 and 741-850.
The per-side path mapping and Git scope cover all six prefixes. Committed
subsets, staged hashes and exact remote verification precede a live
acknowledgement. Two sides require 3,212 shard files, separate smoke
witnesses, one merge and one external report. Independent private
listings, process-group shutdown, disposition receipts and overlap checks
remain necessary on recovery. Missing status or incomparable evidence
stops dispatch. Retain unresolved material outside disposable scratch.
Remove only the verified clean worktree and assigned scratch after backup,
and verify the assigned worker and disk are gone.

Replay lines 644-723 and recount lines 532-575 support the single merge,
exclusive write and pending-only byte check. Preserve adverse exit 1
with the exact blocker message and identical report hash on both passes.
Unknown status, traceback or drift returns to the row. Neither disposition
authorizes registration or adaptive work here.
