# X379 remaining route checks

Place is Google. This is a test batch only. No study, registered draw or changed seed.

Use the pinned library at 30b943026fc284e62460c41dbef16d36a088a5e0 plus the patch. Use
the locked Python 3.13 dev environment and each test's existing deterministic inputs.
From the library root copy the file `evidence/build/remaining.txt` to `../remaining`.
Run `bash remaining.sh j` with j from 0 through 3, one shard at a time. Each shard selects
lines j+1, j+5 and so on. Use the supplied script in `evidence/build`. No xdist.
Use one numerical thread per process. Leave two worker slots for tests that start them.

The list includes the entire module in progress at the local cutoff. Return node IDs,
last lines and timings. For any failure, run only that node on the unmodified pinned
tree with its own source paths. A new failure blocks handoff. Separate absent lean
artifacts and missing installed metadata from regressions. No result changes a label,
threshold or existing study. The three registered replays stay excluded.
