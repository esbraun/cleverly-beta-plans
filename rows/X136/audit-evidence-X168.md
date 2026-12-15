# X136 audit evidence from X168 (discrete-time survival)

One threads cell from X168's CatBoost runner (cleverly-tmle `7fec4e78`, 4 cloud cores, 16 GB):
`TimeToEvent`, 20 intervals, n 100,000, p 100, iterated mean, cross-fitted with 10 folds,
1,200 fits. Tables: [`external-review/library-audit-2026-12-06/evidence/X168/scale/R1-results.md`](../../external-review/library-audit-2026-12-06/evidence/X168/scale/R1-results.md).

| configuration | cold wall s | learner s | peak RSS GB |
| --- | --- | --- | --- |
| `n_jobs=1`, CatBoost `thread_count=4` | 3,669 | 3,533 | 1.46 |
| `n_jobs=1`, CatBoost `thread_count=4`, `thread_limit(4)` | 3,600 | 3,468 | 1.44 |
| `n_jobs=4`, CatBoost `thread_count=1` | 3,922 | 12,911 (sum over workers) | 2.72 |

Four fold workers with single-threaded CatBoost are no faster than one worker with four CatBoost
threads (3,922 s against 3,669 s), and peak nearly twice as high. Wall minus a quarter of the
summed learner time is about 690 s, against 136 s serially. Both are user configurations (Eric,
2026-12-06), so this is information, not a finding.
