# Policy ratio interval runner

**Not cleared.** The cells change with the repair ([independent review](independent-review.md), major 3). The reviewer rewrites this brief on the repaired commit.

Wait for design review before running registered keys. Run from the library root with its src and root first on PYTHONPATH. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS and NUMEXPR_NUM_THREADS to 1. Use four cores and 14 GB total. Keep one process per lane and run the cells of a lane in order.

The smoke used stream 935202, indices 0 through 4 of each law. All 125 sampled data sets returned their 225 readings. The static mediation law fits both scales. The two-key pilot was a subset. The five-key timing in [smoke.txt](evidence/build/smoke.txt) gives cell, count, CPU seconds and elapsed seconds. Scaling to the 100,000 registered data sets gives 4.57 CPU-hours before interpreter startup and scoring. A repeat on the final code at the same smoke indices gives 3.46 CPU-hours ([timings](evidence/build/final-smoke.txt)). The lane budgets below use the slower run. Reserve 10 CPU-hours as in the plan. This is an extrapolation from a short run. Monitor memory and stop a lane before eight hours. A failed job can restart at the boundary of a completed file.

| Lane | Cells | Projected CPU-hours |
| --- | --- | ---: |
| 1 | separable_ratio | 1.55 |
| 2 | mediation_rare, paf_missing_plain, tilt_few, paf_rare, hidden_side, natural, large | 1.01 |
| 3 | incremental_rare, skewed, early_event, part_first, empty_shared, empty_side, paf_hidden, tilt | 1.00 |
| 4 | two_stochastic, paf_median, paf_missing, shared_event, regimens, two_parts, shared_rare, skewed_or, two_ways | 1.03 |

For each cell run the following command, replacing CELL. The registered stream is 935201. Each cell owns 4,000 indices and each index draws its own sample and fold seed. A shard uses a half-open range. For shorter shards use 0 1000, 1000 2000, 2000 3000 and 3000 4000 with distinct outputs. Never replace a lost fit or a withheld reading.

~~~sh
python -m tests.studies.policy_ratio_interval CELL.csv --shard CELL 0 4000
~~~

In a directory containing only the completed shards, expand the file names as separate arguments.

~~~sh
python -m tests.studies.policy_ratio_interval verdicts.csv --score *.csv
~~~

The scorer rejects smoke keys, duplicates and omissions. Retain the raw files, timing and environment, label and failure counts, summary and every control. Inspect any recorded errors before accepting a run. A red supported row stops the merge. No comparator is known. The smoke measures cost and execution only.
