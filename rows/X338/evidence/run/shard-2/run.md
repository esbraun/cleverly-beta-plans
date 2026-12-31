# X338 declared run, shard 2/8: complete

A record of the run. It judges no number.

- Exit code 0 on 2026-12-31 at 13:20:38 UTC. shard-2.log ends with `complete: True`; 52,000 keys, 52,000 files read.
- Commit of cleverly-tmle: ba043e627006ed15107854b74f3cadec5e528454, local branch x338-run in a fresh lean worktree. Fresh output folder; no earlier results or caches.
- Start: 2026-12-31 08:09:23 UTC.
- CPU-hours 19.41 of 20 and hours 4.90 of 7 (shard-2.limits.json). `--limits` was never passed.
- Peak memory of all processes: 2.16 GB.
- Versions: Python 3.13.14 numpy 2.5.4 scipy 1.18.1 pandas 3.1.1 scikit-learn 1.9.1 joblib 1.6.0. Linux, 4 cores.
- Failed draws: 501 and 858 of Rare, both in the list of run_shard.py. None repeated or replaced.

## Calls

| call | run_shard.py from plans main | end |
| --- | --- | --- |
| 1, 08:09 | 27f03de0 | exit 4 at Rare draw 501 |
| 2, 08:29, on the row thread's word | 4433701b | ended by a restart of the machine at 10:48 |
| 3, 10:48, the same command at once | 4433701b | exit 4 at Rare draw 858 (did not converge) |
| 4, 13:20, on the row thread's word | bfaed282 (script equal to c7670530) | exit 0 |

`run.log` is the run's own log from the shard folder. `calls.log` holds what run_shard.py printed at each call.

## Archives

Unpack `archive-1.tar.gz` to `archive-11.tar.gz` in order. Every file of the shard folder, except the
transient `.started` marks, is in at least one. Two checkpoint attempts (10:09 and 10:19) failed because a
`.started` mark vanished while `tar` read it; their partial archives 3 and 4 were committed with archive 5
and are readable.
