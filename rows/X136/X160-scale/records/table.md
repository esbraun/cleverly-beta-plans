# X160 scale records (pinned 6547af18)

Built from each `record.json` (fields `cold`/`fits[0]`, `stages.plan`, `stage_peaks`, `planned`, `counted_fits`). `python -m harness table` leaves wall/learner/overhead blank for these routes, so this table replaces it.

| cell | status | design GB | plan s | fit wall s | learner s (union) | overhead s | peak RSS GB | peak above data (designs) | planned / counted |
|---|---|---|---|---|---|---|---|---|---|
| R0-curve | completed | 0.285 | 0.0 | 26.2 | 0.6 | 25.6 | 0.92 | 1.20 | - / 20 |
| R0-rank100-nokeep | completed | 0.285 | 126.4 | 841.8 | 82.6 | 759.1 | 1.34 | 2.26 | 2000 / 2000 |
| R0-rank100 | memory_budget | 0.285 | 122.9 | - | - | - | 13.98 | - | - / None |
| R0-rank20-nokeep | completed | 0.285 | 21.1 | 137.6 | 16.3 | 121.2 | 0.97 | 1.22 | 400 / 400 |
| R0-rank20 | completed | 0.285 | 21.3 | 125.3 | 16.3 | 109.0 | 6.57 | 20.89 | 400 / 400 |
| pilot-curve | completed | 0.057 | 0.0 | 5.8 | 0.2 | 5.7 | 0.58 | 1.43 | - / 20 |
| pilot-rank20 | completed | 0.057 | 4.9 | 27.2 | 4.2 | 23.0 | 1.52 | 21.07 | 400 / 400 |
