# Policy ratio interval runner

**Not cleared.** The cells change with the repair ([independent review](independent-review.md), major 3). The reviewer rewrites this brief on the repaired commit.

Wait for design review before running registered keys. Run from the library root with its src and root first on PYTHONPATH. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and NUMEXPR_NUM_THREADS to 1. Use four cores and 14 GB total. Keep one process per lane and run the cells of a lane in order.

The repair smoke used stream 935202, indices 0 through 4. The four ten-fold mediation cells returned all 50 readings on 20 samples ([output](evidence/repair/smoke.txt)). Counts and coverage by label are descriptive. Keep the hold until review clears the design.

| Cell | Keys | CPU seconds | Elapsed seconds |
| --- | ---: | ---: | ---: |
| mediation_rare | 5 | 5.8594 | 5.9707 |
| incremental_rare | 5 | 3.2969 | 3.3434 |
| mediation_plain | 5 | 6.7812 | 6.8116 |
| incremental_plain | 5 | 4.2344 | 4.2911 |

Using these timings and the [earlier smoke](evidence/build/smoke.txt) for the other 23 laws gives 8.19 CPU-hours for 108,000 samples before startup and scoring. Reserve 10 CPU-hours. This extrapolates from five keys per law. Monitor memory and stop a lane before eight hours. A failed job can restart at the boundary of a completed file.

| Lane | Cells | Projected CPU-hours |
| --- | --- | ---: |
| 1 | separable_ratio, skewed, shared_event, paf_rare, hidden_side, natural, tilt | 2.06 |
| 2 | mediation_plain, paf_median, early_event, regimens, two_parts, skewed_or, two_ways | 2.06 |
| 3 | mediation_rare, two_stochastic, paf_missing, tilt_few, empty_shared, empty_side, paf_hidden | 2.03 |
| 4 | incremental_plain, incremental_rare, paf_missing_plain, part_first, shared_rare, large | 2.03 |

For each cell run the following command, replacing CELL. The registered stream is 935201. Each cell owns 4,000 indices and each index draws its own sample and fold seed. A shard uses a half-open range. For shorter shards use 0 1000, 1000 2000, 2000 3000 and 3000 4000 with distinct outputs. Never replace a lost fit or a withheld reading.

~~~sh
python -m tests.studies.policy_ratio_interval CELL.csv --shard CELL 0 4000
~~~

In a directory containing only the completed shards, expand the file names as separate arguments.

~~~sh
python -m tests.studies.policy_ratio_interval verdicts.csv --score *.csv
~~~

The scorer rejects smoke keys, duplicates and omissions. Retain the raw files, timing and environment, label and failure counts, summary and every control. Inspect any recorded errors before accepting a run. A red supported row stops the merge. No comparator is known. The smoke measures cost and execution only.
