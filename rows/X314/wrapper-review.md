Needs another review. 0 blockers, 1 major, 1 minor, 0 nits.

## X314 VM wrapper implementation review

Static review of plans `bf01c50b84ac` against library `fc4b3f216c0`. Scope covers `shard.sh` and its interfaces. The backup implementation has a separate review. No tests, cloud calls, data access or study runs. The driver remains gated by `REVIEWED = False`.

## Verified, no finding

- The launcher suffix, eight CPU check, upstream and clean tree guards, driver LF checks, approval gate, thread limits and locked environment agree with the declared invocation. For example, shard 2/3 passes the corresponding VM suffix and uses the declared counts. The driver and helper both add primary keys only on shard 3/3.
- The helper flags and wait exit codes match. Logs stay outside output. A pending live snapshot can coexist with a finished process. Once acknowledged, another check requests final validation. A successful process exit alone cannot produce an acknowledged final snapshot.
- The operator lock serializes capture and state changes. The transfer lock bars acknowledgment while an upload proceeds. Each attempt uses a fresh destination with conditional writes and sends the receipt last. Verification, private retention and checkpoint push remain operator responsibilities before acknowledgment. Recovery requires the trusted SHA and complete private chain on an equivalent VM.
- No shared tests, thresholds or exemptions changed in this scope.

## Findings

### M1 major. Losing the supervisor can freeze backups while the driver still runs

`rows/X314/shard.sh:83-86,95-106,123-126,141-144,156-160`. The watched PID belongs to the Bash process waiting for Python. If that shell alone is killed, Python can keep fitting and writing checkpoints. The next check sees a missing PID and no done file, captures a valid incomplete stamp as stopped and returns 11. Acknowledgment makes stopped permanent. Even an explicit snapshot now skips capture. The operator can lose later work or start recovery while the original driver is live. A disconnected start between spawn and PID publication can also strand an active run without a usable monitor. The pilot launcher at `rows/X314/pilot.sh:83-93` also watches the supervising shell.

Have the detached process publish its own identity atomically before launching work. Track the actual driver and ensure its writers have quiesced before accepting a stopped state, for example with a dedicated process group and a check for remaining live members. Keep ambiguous states recoverable and prohibit parallel relaunch. Preserve independent final validation. Add a synthetic shell fixture with a surviving child that writes after supervisor death and a launch interrupted before PID publication. Check that neither permits an acknowledged stop while work continues.

### m1 minor. A failed restore consumes the only start

`rows/X314/shard.sh:76-80`. If one private folder is missing after transfer, restore refuses before publishing output. Correcting the transfer and repeating start then fails at the existing started directory, even though no computation began. Under the existing operator lock, check for a prior start before restore and create the one-shot marker after successful validation and restore, before dispatch. Cover a missing-folder retry and rejection of a second actual launch.

## Remediation pending repeat review

- M1. The detached session leader publishes its own PID and Linux start ticks atomically before it replaces itself with the driver. Missing identity or a conflicting start time blocks terminal classification and repeat dispatch. After the driver exits, a live member of its session keeps the snapshot eligible for later captures. Once all writers exit, the driver's complete stamp selects final validation. Only the backup helper can certify a complete snapshot. If identity remains ambiguous, confirm deletion of the original VM before recovery.
- m1. The operator lock covers restore. The wrapper refuses any prior start, creates the one-shot marker after successful restore and keeps it through dispatch and any interruption.
- [Synthetic Linux fixture](test_shard.sh) covers a failed transfer and retry, delayed PID publication after the caller exits, conflicting start ticks, a surviving writer after driver death, acknowledgment while it lives, subsequent stopped capture and duplicate start refusal. Run `bash rows/X314/test_shard.sh` from a plans checkout on Linux with procps, util-linux, GNU coreutils and Python 3.11+. Git, transport and driver calls use local doubles in a disposable home. Git Bash syntax checks passed for both files. Linux execution remains pending. No VM or study ran for this remediation.
