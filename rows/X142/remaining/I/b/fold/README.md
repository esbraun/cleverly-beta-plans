# X142 part I-b: folding the grid (row thread)

Inputs: the grid records `../out/` (plans branch `claude/x142-ib-grid` f60c0ee3; cleverly-tmle
872c295fa9). 865 of 871 cells finished. Six `SDR` cells at T 8, 10 folds, B 320, n 20,000
(both designs, R 1 and 4, traced and resident) were killed for memory twice on the 15 GiB box:
the n 5,000 cells of that shape read 3.5 GiB (735 KB per unit), so about 14 GiB at n 20,000.
The refit predicts 30.4 GiB for them, so the guard refuses them on such a machine.

All scripts run with `PYTHONPATH=<cleverly-tmle claude/x142-ib>/src` (it adds the `B_n` term).

1. `rss_counts.py rss-counts.jsonl`: the guard's counts of the 38 resident records (rss_gap.py
   does not write them), by rebuilding each case and stopping the fit at the guard.
2. `ib_fit.py constants-ib.json > fit.out`: families `ltmle_continuous_tablefree` and
   `sdr_continuous_tablefree` (both bin designs), part D's program (relative objective, margin
   1.35, ceiling 3.5). The guard's terms alone were infeasible under the ceiling and read up to
   10.4 at n 20,000, B 392 (`fit` without ceiling): the table-free density holds a part that does
   not grow with n, about 0.6 MB per counted bin. The term `B_n` (`bins / n`, so `8 B` bytes per
   constant) makes the ceiling feasible. Fitted 781 cells 1.35 to 3.50; checked 44 (band,
   bins_check, dens_check) 1.35 to 2.89; one-worker resident 14 1.33 to 2.39; sealed finals 1.76
   (`SDR` T 6, R 3, 5 folds, B 240, n 30,000) and 1.95 (`LTMLE` index, T 4, width 60, n 300,000).
3. `FITSHARE=<cleverly-tmle>/tests/diagnostics/x106_j2d_memory/x157/fit ib_share.py
   constants-ib.json > share.out`: the worker share from the 24 `jobs` records through the
   `fitshare.py` adapter. Points: LTMLE (3, 0, 1, 0), (10, 0.063, 1, 0); SDR (3, 0, 1, 61 MiB),
   (10, 0, 1, 0); lowest predicted / rise 1.291 (the program's floor 1.29).
4. `ib_box.py constants-ib.json > extbox-ib.out`: fitted bounds at up to 100,000 units; the
   cells above 100,000 units form one extension box per family (`LTMLE` to 1,000,000 units with
   T 4, 10 folds, width 60, 290 bins; `SDR` to 500,000 with T 4, 3 folds, width 17, 92 bins).
   Floor check: none.

Next: cleverly-tmle branch `claude/x142-ib` (design rev 3.1 "Code"), `ib/` beside `part_h/`.
