# X423 remaining unit checks
Place: Google

Apply the final library patch at the pinned BASE. Use the locked Python 3.13 development environment. From the library root pass the shard number to bash with evidence/build/remaining.sh. For each number in remaining.txt run one job, at most three at once. Use the fixture seeds in the named tests unchanged. No study runner, no registered draws and no simulation.

The file remaining.txt names the files whose full run did not finish before the local CPU limit. Restart each incomplete file including any cases already run. Keep the last line, node IDs and tracebacks. For any non-artifact failure, compare just that case on BASE in its own environment. A build-only failure blocks acceptance and requires repair. Report a failure on both separately. An unavailable study artifact alone is inconclusive. No label, law or gate follows from the elapsed time.

1. test_drtmle_projection_coding.py stopped during test_product at the CPU limit.
2. test_projection_basis_longitudinal.py stopped in the competing-risk checks at the time limit.

With ROW set to the row folder, use `bash "$ROW/evidence/build/remaining.sh" 1` and `bash "$ROW/evidence/build/remaining.sh" 2`. The file remaining.txt must sit beside the script.
