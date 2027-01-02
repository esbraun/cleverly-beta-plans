# X413 final verification
Place: Google

Run the six shards in order with the full checkout, locked dev environment and docs dependencies.
From the parent of the two trees use `bash plans/rows/X413/evidence/build-5/remaining.sh N` for N from 0 through 5.
Use one worker. Keep the fixtures' own seeds and the two constant-level exclusions.
Do not run studies or any node that draws a registered key. Screen additions before running.
Collect the failing node IDs, compare those alone on BASE and report new failures.
Shard 0 decides sweep completeness, 1 the join, 2 the static and ledger checks, 3 docs,
4 public exports and 5 memory. Each needs zero failures. No result authorizes changing a line or label.
The remainder of the search inventory is in evidence/build-5/candidates.txt.
