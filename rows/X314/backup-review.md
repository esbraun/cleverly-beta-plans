Needs another review. 0 blockers, 2 majors, 1 minor, 0 nits.

## X314 shard backup implementation review

Reviewed both complete Python files at plans `92420550e0e7` against the provisional library at `fc4b3f216c0`. Static review only, as assigned. No tests, study data, runs or cloud access.

## Verified, no finding

- The reference uses the actual study's RUN and the driver's schedule. Property keys use properties and the last shard adds primary. The 24 lowercase hex characters, relative paths, canonical key, clean Git state, and CPU and BLAS fields match the driver.
- On Linux a first invocation or a restart from an interrupted invocation starts with zero elapsed seconds and no completed runs. The log hashes that starting stamp before ShardedRun publishes success. The final suffix and single completed run match that ordering. Previous failed log blocks can precede the last block.
- Under the documented trusted reference and tip, serialized capture and immutable storage assumptions, the chain binds parents, exact checkpoint indices, part sizes, hashes and private bytes. Only newly verified parts and the receipt enter the public staging directory. Restore checks the full private chain and publishes to a fresh directory after verification. No checkpoint is unpickled by this helper.
- The tests cover changed completed bytes, missing and corrupted uploads, wrong identity, final completeness, gzip damage, duplicate keys, split parts and repeat staging. No shared tests, evidence thresholds or exemptions changed.

## Findings

### M1 major. A live capture can change retry history

`shard_backup.py:105-136,225-230,328-333` and `tests/studies/evidence/replication.py:454-466,632`. During recovery from a broken pool, the driver increments a key's kills file before unlinking its started file. Inventory can read started before the transition and the incremented kills afterwards. Both pass validation, and the shard stamp stays unchanged. On restore the driver counts that same interruption again. Conversely, a directory listing taken before kills was created can lose the interruption when started disappears before its read. The count feeds the recorded attempt at replication.py:346-358 and determines which keys run alone. The static fixture with both files present is also a legitimate active retry, so simply rejecting that combination would lose valid state.

Coordinate capture with the driver's kill accounting. For example, serialize the short marker transition and inventory with the same lock held outside the output, or have the driver provide a consistent marker snapshot. Keep the valid active retry case. Add a deterministic interleaving fixture for a first kill and for a repeated kill. Check the effective attempt after resume, including an actual retry that started after the transition.

### M2 major. Public parts can contain unscreened exception text

`shard_backup.py:245-259,281-308` copies every compressed checkpoint byte to the public chain. Separating private.bin protects the log, stamp and markers. It leaves a second text channel in the payload. At `tests/studies/evidence/replication.py:342-358,382-419,445-449` a recorded fit failure carries the exception message with only line endings replaced. A recordable library exception containing a private path or account identifier will survive gzip and every integrity check. The privacy assertion in `test_shard_backup.py:test_incremental_and_final` puts its sentinel in private metadata only.

Keep the original recovery bytes private and gate public staging on a producer-side check for publishable outcomes. For example, have the trusted producer explicitly identify failure-bearing checkpoints for private review before publication. Bind clearance to the checkpoint hash. Do not deserialize downloaded pickles or rewrite outcomes. Add a synthetic failure payload containing a private sentinel and require that no uncleared bytes reach the public directory. Spell out the private recovery and checkpoint push procedure in the brief.

### m1 minor. Windows production differs from Windows verification

`shard_backup.py:130,143-144,160-162,171` requires LF in markers and the stamp and reconstructs the starting digest with LF. Native Windows Path.write_text in `tests/canonical/sharded_run.py:96-99` and `tests/studies/evidence/replication.py:443,464` emits CRLF, while run_log explicitly writes LF. Binary fixture writes mask this distinction. A Windows operator verifying Linux VM bytes is fine. For the stated VM scope document Linux-only production and restore, and test that a Windows operator preserves those bytes. If native Windows production is needed, validate the producer's line endings and hash the corresponding original stamp bytes.

## Remediation for independent re-review

- M1. Directory traversal checks allowed names. Every scheduled key gets direct
  lookups of kills, started, checkpoint and temporary files, including absent
  names. Oppositely ordered stat passes bracket marker reads. Only that key is
  retried if it changes. Without a complete checkpoint, simultaneous kills and
  started require strictly later started modification time on the Linux disk.
  A tie or persistent transition stops capture. Retry capture after the marker
  settles. First and repeated kills were interleaved with observation, both
  with and without a newly started retry. The restored effective attempts match.
- M2. The pinned producer inspects protocol 5 opcodes without executing pickle
  instructions. Only the driver's successful outcome ending in None as tuple
  item two gets clearance. The trusted receipt SHA binds clearance to every
  checkpoint digest. This assumes the reviewed driver and its successful
  payload schema. A failure or unknown structure withholds the whole snapshot.
  Verification checks the downloaded bytes before reporting a private-only
  snapshot. Keep that full original download and trusted receipt privately
  for diagnosis, withhold push and acknowledgement, and stop for review.
  Capture and restore refuse an uncleared ancestor. No outcomes are rewritten.
  A synthetic exception sentinel in a mixed snapshot never reached staging.
- m1. The CLI limits production and restore to Linux. Windows verification
  uses binary I/O throughout. The synthetic round trip checks the original
  LF log, stamp and marker bytes and exact public parts on a Windows operator.
- Ten lightweight synthetic tests passed with
  `python -B -m unittest test_shard_backup` from `rows/X314`. No study runs,
  library modifications, shared test changes or cloud access.
