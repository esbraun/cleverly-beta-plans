# X153-R0-greedy-insample (stopped by hand at 12.9 GB)

Spec `specs/R0-greedy-insample.json`: point law n = 100,000, p = 100, binary outcome, L0,
`CollaborativeTMLEMethod(cross_fitting=CrossFitting(enabled=False))` (default greedy strategy),
cleverly-tmle 952a8ccf, 4 cloud cores, 15 GB machine. Planned: 1,011,056 fits (exact).

The harness gives no record for a killed cell, so the trace below was read from `ps` RSS and the
learner log (lines count fit and predict_proba calls; 4,611 of them were fits at the stop).

| clock | learner-log lines | RSS GB |
| --- | --- | --- |
| fit0 start | 0 | 0.62 |
| +1:10 | 1,276 | 6.35 |
| +1:31 | 1,716 | 7.01 |
| +2:00 | 1,850 | 7.01 |
| +3:00 | 2,910 | 8.21 |
| +4:00 | 3,880 | 8.75 |
| +5:00 | 4,836 | 9.50 |
| +6:00 | 5,788 | 10.41 |
| +7:00 | 6,758 | 10.95 |
| +8:00 | 7,682 | 11.88 |
| +9:00 | 8,574 | 12.50 |
| +9:31 | 9,038 (4,611 fits) | 12.86 |

Stopped at 9 min 31 s, 0.46% of the planned fits, because the machine has 15 GB.
Growth: about 2.6 MB per mechanism fit, linear. Rate: 4,611 fits in 550 s, about 8.4 fits/s,
so the planned 1.01M fits need about 33 h at this rate (the rate falls as the candidate sets grow).
`p06_greedy_cache.py` attributes the growth to `_Selector._cache` (one (n, 2) float array per
candidate covariate set, never evicted).
