# X137 part 3: hazard_separable memory-guard refit

Why: the separable walk moved to row blocks (cleverly-tmle `1c0afbfb`, bit for bit the old
result), so its traced peaks fell by a factor of 2.02 to 4.21 (median 2.48) and the shipped
`hazard_separable` constants over-predicted beyond the guard's 3.5 ceiling.

Runs (this thread, candidate `1c0afbfb` source):
- `grid.py N OUT.jsonl hazard_separable` with `cases.py` on the `sep-{5000,20000,100000}.json`
  case lists: the same 98 fitted and 3 checked cells as the shipped calibration, traced again.
  `new-sep.jsonl` (101 rows, all ok); `old-sep.jsonl` the shipped rows for the same cells. About
  1.36 CPU-h in all.
- `pooled-sep.jsonl`: the one pooled-guard check cell (n 20k, T 8, P 18, F 10, R 2, J 2) on the new
  walk with `grid_x137.py sep`: peak 98.4 MB (was 208 MB), prediction 157.7 MB, 1.60.

Fit: `fit.py` (same settings as the shipped fit, margin 1.35, ceiling 3.5) over the new rows:
`new-sep.json` / `new-sep.out`. `old-refit.*` is the old rows refitted with the same program, as a
check that the program reproduces the shipped shape. Readings of MARGIN x draw / peak on the new
fit: fitted 5k 1.35 to 1.68, 20k 1.35 to 1.67, 100k 1.93 to 2.30; checked 1.38 to 1.39.
`ratios.py CONSTANTS INPUT` reprints the table. The constants are in tmle
`tests/diagnostics/x106_j2d_memory/separable/`, which `generate.py` overlays on the shipped set.
