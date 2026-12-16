# X170 re-measure: the thread's reading

Cells: [table.md](table.md), per-cell records under `cells/`, run on a 2.30 GHz Xeon (ladder-C
ran on 2.10 GHz, so the pre-fix calibrator `calib-n10000` ran on this machine). Read by the rules
registered in [../../brief-remeasure.md](../../brief-remeasure.md). Warm medians of three unless
marked (1 = one warm fit); walk = the sum of the pass lines of the last fit.

| cell | blocks kept | steps / halvings | warm wall s (min-max) | walk s |
| --- | --- | --- | --- | --- |
| calib-n10000 (pre-fix f29d9f85) | 455/455 | 2 / 6 | 164.5 (156.5-169.5) | 107.3 |
| all-n10000 (8e9) | 455/455 | 2 / 6 | 152.7 (149.6-164.0) | 91.2 |
| after-n10000 (default) | 203/455 | 2 / 6 | 160.5 (158.7-167.9) | 94.6 |
| b1g-n10000 (1e9) | 82/455 | 2 / 6 | 171.3 (1) | 102.6 |
| model-all-n10000 | 455/455 | 1 / 2 | 76.8 (74.3-78.4) | 53.7 |
| model-n10000 | 203/455 | 1 / 2 | 81.3 (78.6-82.3) | 59.2 |
| long-all-n10000 | 455/455 | 17 / 0 | 351.4 (1) | 245.4 |
| long-n10000 | 203/455 | 17 / 0 | 760.0 (1) | 687.1 |
| ret-n30000 (12e9) | 1266/4286 | 1 / 3 | 789.3 (783.6-836.6) | 482.8 |
| after-n30000 (default) | 192/4286 | 1 / 3 | 895.6 (854.5-908.1) | 547.8 |
| b1g-n30000 (1e9) | 67/4286 | 1 / 3 | 841.6 (1) | 507.6 |
| after-R0 (100k, default) | 135/50000 | timed out at 3 h | - | 4 passes: 634, 2315, 2347, 2773 s |

Every pair returned identical estimates (psi equal to the last digit), the calibrator included.

- **F3 at 10k:** the fix ran the fit 7% faster (164.5 to 152.7 s) and the walk 15% faster (107.3
  to 91.2 s), on the same machine. The walk is still about n x G x J per pass: at R0 each pass
  took 35 to 46 min and the walk had not finished at 3 h. The price before the fit was 2.7 h
  (1.9 to 6.3) for the whole walk; four passes took 2.2 h and the walk needs at least two more
  (another step and the final pass), so the point price is low at R0 and the true time sits in
  the band's upper half. F3 stays open as a blocker unless Eric amends the threshold (card of
  12-16).
- **F4, default walks:** after/all +5.1% wall, +3.7% walk; model pair +5.9% wall, +10% walk;
  30k default against 12e9 +13.5% wall. Each is inside the registered line, max(5%, three times
  the warm spread) (spreads 9.4%, 5.3% and 6.7%), so the 2 GiB cap stays for every source. At 30k
  the 1e9 cell ran faster than the default, so that gap is mostly noise. The model pair predicted
  66,408 more rows (226,584 against 160,176) in 3.2 s more: a learner whose predict costs c
  seconds per row pays about 6.6 c per unit at 10k under the cap.
- **F4, long walk:** 17 steps took 2.2 times the wall (2.8 times the walk) under the default
  cap: over the line. Per the registered rule the technical reference states the trade-off with
  these times and that `max_memory_bytes=` keeps more blocks (code branch commit after 9cfc0cd6).
- **F4 at R0:** peak 1.86 GB against 8.87 GB before the cap; the walk plan kept 135 of 50,000
  blocks (2 units each) and predicted a 1.07 GB peak with none kept, plus about 1.0 GB of kept
  blocks. F4 is fixed.
