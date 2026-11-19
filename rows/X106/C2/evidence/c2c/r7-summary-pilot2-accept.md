# R7 pilot 2 and acceptance (2026-11-18)

Code cleverly-tmle main 543c874, 4 vCPU. Harness unchanged except `size_r7.py` now takes the pilot phase and T as arguments.

- Pilot 2 (`c2c-pilot2-32k`, 5 pairs): ratio 1.5295, SD of log ratio 0.012, lower 95% bound 1.5068, so T = 1.50 (`r7-threshold.txt`; pilot 1 would have given 1.45, so the memory fix did not cost wall time). Sizing: 7 pairs.
- Acceptance (`c2c-32k`, 7 pairs): all hashes equal, all completed. Medians: one thread 638 s, four threads 411 s. Ratio 1.5475, lower 95% bound 1.4902 < T = 1.50: **ratio claim not met** (by 0.01). Memory readings pass: every pass 1.061 to 1.075 times the prediction, fit totals 1.071 to 1.078 (limit 1.15). Incremental RSS 9.98 GB (one thread) and 9.83-9.89 GB (four threads).
- Not rerun to change the result. Output: `accept_r7.txt` (from `accept_r7.py`).
