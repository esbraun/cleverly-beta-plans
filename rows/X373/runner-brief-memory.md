# Memory guard completion

Place: Google

Run test_continuous_survival_memory.py on Linux in the locked 3.13 development environment, with the library source and repository root on PYTHONPATH. Keep the tests' own fixed inputs and seeds unchanged. No study jobs, registered draws or new thresholds.

Use eight shards numbered 0 through 7. On separate quiet workers set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. From the library root run python with evidence/build/shard.py from this row and the shard number as the only argument. Archive node IDs, last lines, exit codes and failures. Check that every collected case ran once across shards.

Run only failed cases on ab7b9df6ae9d323ca24831803b1a2ad1e06a211b under the same conditions. A build-only failure blocks acceptance and needs repair. An identical failure is separate from this change. Do not adjust a memory allowance or support label.
