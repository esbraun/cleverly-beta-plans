Merge after fixes. All prior findings resolved. 0 blockers, 0 majors, 0 minors, 0 nits.

## X314 shard backup repeat review

Reviewed the remediation in `backup-review.md` and the two backup Python files'
diff from plans `92420550e0e7` to `9b90f09bd9c6` against the affected driver
interfaces at library `fc4b3f216c0`. Static review only. No tests, studies,
real checkpoints or cloud resources were used.

## Verified, no finding

- M1. In `shard_backup.py:101-173`, both observation passes include absent
  paths. A first or repeated increment between passes invalidates that
  observation. During the driver's increment before unlink
  (`tests/studies/evidence/replication.py:454-466`), an older or tied started
  marker prevents capture. A later started marker represents an active retry.
  This relies on ordered local Linux file timestamps. For k previous kills
  the two stable post-transition cases restore attempts k + 2 and k + 3
  respectively, as the interleaving fixture checks. Completed keys discard
  started markers as the driver does.
- M2. The pinned driver writes a fresh protocol 5 tuple. A failure record
  ends its dictionary before the outer tuple, so it cannot supply the
  successful second item's NONE opcode. Embedded bytes cannot impersonate
  opcodes. The trusted receipt binds clearance and part hashes together.
  A mixed snapshot is checked privately before refusal and cannot be staged,
  restored or extended. The sentinel and tampering fixtures exercise both
  paths. This check assumes the trusted producer and reviewed success schema.
- m1. The command guard at `shard_backup.py:424-425` leaves only verification
  available on Windows. Binary staging and the round-trip fixture preserve
  Linux LF bytes and compressed parts. No shared tests or exemptions changed.

## Findings

None.
