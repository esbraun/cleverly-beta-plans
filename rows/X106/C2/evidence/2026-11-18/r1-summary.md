# R1 summary (runner, 2026-11-18, cand 0a312ae, base 5d34744; 4 cores, 16.9 GB, available_memory 14,076,350,464 B)

| cell | status | wall s | steps | halvings | grid | ru_maxrss B | hash |
|---|---|---|---|---|---|---|---|
| cand 16k | completed | 237.3 | 4 | 9 | 9508 | 7,615,553,536 | 7a7cff72... |
| cand 32k | completed | 633.2 | 1 | 6 | 19203 | 11,462,746,112 | cd83075c... |
| base 16k | ContinuousSurvivalMemoryError (24.09 GiB predicted vs 13.11 GiB budget), 0.05 s | | | | | | |

Both candidate runs: ru_maxrss <= available_memory (PASS).

Phase readings (window peak_since_last minus vmrss at window start) vs walk_prediction:
- nuisance 16k 13.7 MB vs 14.3 MB; 32k 21.4 MB vs 27.7 MB (within)
- initial 16k 14.0 MB vs 27.2 MB; 32k 16.8 MB vs 36.2 MB (within)
- walk 16k 7.399 GB vs 6.802 GB predicted (+8.8%, EXCEEDS); 32k 11.231 GB vs 10.500 GB (+7.0%, EXCEEDS)
- fit total (ru_maxrss - fit_start vmrss) 16k 7.417 GB, 32k 11.262 GB, vs walk-phase predictions 6.80 / 10.50 GB (EXCEEDS by 9% / 7%)

Passes (kind, seconds, blocks kept): 16k: 15 passes, all 593 of 593 kept, initial 20.4 s, step/final 11.0-18.5 s (mean step 14.3 s), nothing rebuilt.
32k: 936 of 2462 blocks kept (13 rows/block, grid_kept 12985 of 19203): initial 70.6 s, step 192.4 s, step 203.8 s, final 78.2 s (1526 steps replayed in the final pass).

Cost model seconds = a + b*n*rebuilt/1000: a = 14.3 s (16k, rebuilt = 0); 32k step passes (rebuilt = 1526 blocks) ~198 s gives b = 0.0038 s per 1000 unit-blocks.
Per-cell view: a non-rebuilt pass costs ~92 ns per (unit, grid time); a rebuilt step pass at 32k ~0.96 us per rebuilt (unit, grid time).
100k extrapolation: M ~ 60k, kept grid ~ 2-3% of M under a ~13 GB budget, so nearly every block is rebuilt: step pass ~ 5,800 s, initial pass ~ 700 s.
Even with the 32k pass count (1 initial + 2 step + final ~ 0.4 step) the total is ~ 14-15 h; at 16k's pass count (15) it would be far larger. Predicted 100k total > 10 h: per brief R1, STOP before R2.
