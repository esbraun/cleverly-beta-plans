# X314 provisional shard operations review

**Hold for fixes and repeat review.** Three should-fix findings. No declaration changes. No dispatch authority.

Static review of the Windows operator and Linux shard path in plans `a198d1b382f4` against the provisional library `fc4b3f216c0`. No cloud access, study, smoke, result inspection or merge rehearsal. The declaration, sizing, placement decision and separate merge procedure remain outside this review.

## Findings

1. **Should-fix. Make the setup fetch reproducible.** `shard-brief.md` lines 106–113 use a one-off URL with a blobless fetch in an empty repository. The next three reads need omitted blobs. Their availability depends on Git retaining a usable promisor for the URL. Avoid this dependency by adding the named plans origin before fetching the pin with the filter, as in `forecast-brief.md` under VM. Check FETCH_HEAD and all three extracted files before setup. This is a portability risk identified by inspection, not a reproduced VM failure.

2. **Should-fix. Cover sustained checkpoint push failure before launch.** `shard-brief.md` lines 55–70 and 236–238 print one origin and describe lost-response replay. `shard_push.py` lines 26–27, 76–78 and 129–133 require a specific single fetch and push URL and use only Git push. A legitimate URL spelling outside that list or a persistent server-side commit_refs rejection can leave the first receipt pending. Check both exact URLs and author configuration before reservation. Supply the reviewed operator-side REST fallback required by `guide/studies.md` lines 86–87 or obtain an explicit exception with a bounded hold procedure. Preserve the exact checked parent, delta, public bytes and message, verify the remote commit, reconcile the publisher and record the resulting pair before ack. Never upload the private folder through the fallback.

3. **Should-fix. Bound the time with a pending receipt.** `shard-brief.md` lines 145–154 suggest snapshot and a second session to protect the 30-minute interval. In `shard.sh` lines 148–159 both check and snapshot return the existing pending digest until ack moves it to current at lines 193–195. Two capture attempts of up to ten minutes each and a ten-minute upload alone can use the full interval before Windows download and Git publication. Give a deadline from the previous verified backup, budget the whole cycle using observed transfer times, and specify early escalation and a safe hold if the deadline is threatened. A second session can observe exit but cannot capture a newer state while pending. Do not clear pending or acknowledge early to make the interval.

## Checks retained

The one-based allocation including primary on the last index matches `ShardedRun.checkpoint_files`. The review flag blocks this provisional pin. The VM wrapper separates stdout from output and validates the live branch before start. A process exit can coexist with an older pending receipt. The brief correctly requires a later acknowledged finished receipt and complete counts. The private reference and every private ancestor are required for restore. Retain the independent SSH digest, private-only refusal, exact ownership check and disk inventory through remediation.
