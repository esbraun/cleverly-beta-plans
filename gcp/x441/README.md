# X441 confirmation run, 2027-01-02

- Commit `9bad9410cdb6c10e1da2c17bec78db31c730a57d`, digest `1fffca84a46b4ec1cb186c95d8aee535842a13be82daae0751f2cb4461cec3f4`, the same on all eight machines. 88,000 tasks, 736,000 rows.
- Eight Spot c3d-standard-8, label `x441-b`, one shard each. Label `x441-a` reserved hours, but its launch command broke off before it created a machine.
- Every shard completed in one block of 7 minutes, one attempt, no retry, no preemption. Machine 5's first setup ended on a download error before any run, and was repeated from an empty folder.
- Merge: once, from eight restored exports, exit 0, 312 seconds. All six decisions pass. Nothing withheld, nothing failed.
- The first restore call named its two folders the wrong way round and was refused before it wrote anything. The driver reads the export from `--root/INDEX` and writes to `--output`; the brief's example does not say so.
- Results: cleverly-tmle branch `x441-confirm-results`. Exports: branch `x441-confirm-ckpt`, repacked without owner names in the archive headers. `snapshots.sha256` lists the original archives first, then the repacked ones.
- `s1.txt` to `s8.txt` hold each machine's setup log, run log, packages and processor time. Names of machines, folders and buckets are replaced.
