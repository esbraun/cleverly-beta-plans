# X137 part 1, implementation review 4

Reviewer: Opus 5.5, medium effort, on cleverly-tmle commits 4cced0c5 (hazard `direction` over a
contiguous buffer) and d5efb460 (the pooled guard term refitted on main after X168-F6, #1021).
Verdict: fix then merge. Commit 1 is bit-identical to b8768726 on 180 random `direction` states
(0 byte mismatches over shapes n 3-40, T 1-8, causes 1-3, regimens 1-2, held full cells, shared
and per-unit coefficients, weighted, trimmed and q branches).

## Findings and remediation

| # | severity | finding | remediation |
| --- | --- | --- | --- |
| 1 | major | Default `c_stack` (0.132 per stacked cell) was fitted on a fixture where about 26% of the stack is at risk at T = 20, so cells with 99% of units at risk to the last node read 0.98 to 1.08 (no margin). | `cal/grid_x137.py` adds the `atrisk` set (28 fitted cells: im, hz and sdr at 20,000 units, T 8 and 20, p 18 and 98, folds 10 and 1, plus im and hz at 100,000 units, T 20, p 98) and `atrisk_check` (3 held-out cells at 50,000 units, T 12, p 48), keeping 99% of units to the last node. `cal/fit5.py` refits on all 86 records (`cal/cells.jsonl`): default c0 11.66 MB, stack 0.881, rows 4.35, design 1.40; sdr stack 0.616, rows 7.45, design 2.67 (units of 8 n). Fitted cells read 1.35 to 3.28, held-out 1.48 to 2.49 (`cal/fit.out`). The reference states the at-risk grid. cleverly-tmle e5b33c35. |
| 2 | minor | The plan's node-wise before/after record was missing. | Table below (`cal/guard-table.py`, predictions `cal/guard-main.json` and `cal/guard-final.json`). Node-wise ratios rise or hold, none falls below its earlier band, so the node-wise constants stay as they are (plan part E). The hazard cells above 3.5 are at T = 20, outside the node-wise T box, where the preview already names an extrapolation. No cell that completes within 15 GB is refused at 15 GB: the largest prediction is 9.62 GB. |
| 3 | minor | Two docs waivers were stale and the user guide's "1.6 GB" had no source. | Waivers reworded. The user guide now quotes the recorded 1.28 GB traced (about 1.3 GB) at 100,000 people, 20 points and 101 columns, against 10.0 GB before (X168-F5/F6), and 2.43 GB with 99% at risk (`cal/cells.jsonl`). cleverly-tmle e33db266. |
| 4 | minor | `generate.py` cited `fit2.py`. | Cites `rows/X137/cal/grid_x137.py` and `fit5.py`. |
| 5 | nit | Test edits are not weakenings. | Kept. Per X168, the traced test now also has an `SDR` cell (4,000 units, 8 nodes, 201 columns) where the pooled phase outweighs the draw; zeroing the `sdr` group's stack, rows and design constants turns it red (0.87 of the peak), and the iterated-mean cell moved to the same size (0.80), since at 2,000 units the refitted default `c0` alone covers the peak. |
| 6 | nit | Reference lines 129-162 characters; "holds its k node designs" against a (k + 1) design term. | Rewrapped to 100 columns; the text says a phase holds its k node designs and about one more while it gathers a block. |

## Guard prediction over peak, before and after (ladder, RSS above the data)

Before is b8768726's memory with main's guard (4e57880a, after X168-F6); after is the final code
(cleverly-tmle e33db266). Pooled R0
peaks run in ladder lane C.

| cell | before: predicted, peak, ratio | after: predicted, peak, ratio |
| --- | --- | --- |
| `im-R0` | 1.50 GB, 1.04 GB, 1.44 | 1.50 GB, 0.96 GB, 1.56 |
| `hz-R0` | 3.27 GB, 1.15 GB, 2.85 | 3.27 GB, 0.91 GB, 3.61 |
| `im-n300k` | 4.31 GB, 2.52 GB, 1.71 | 4.31 GB, 2.71 GB, 1.59 |
| `hz-n300k` | 9.62 GB, 3.40 GB, 2.83 | 9.62 GB, 2.68 GB, 3.59 |
| `im-p20` | 0.97 GB, 0.66 GB, 1.47 | 0.97 GB, 0.66 GB, 1.47 |
| `hz-p20` | 1.91 GB, 1.18 GB, 1.62 | 1.91 GB, 0.91 GB, 2.11 |
| `im-pooled-R0` | 11.01 GB, not run | 3.51 GB, not run |
| `hz-pooled-R0` | 16.05 GB, not run | 4.00 GB, not run |
| `im-pooled-cf0-n30k` | 3.37 GB, 1.90 GB, 1.77 | 1.13 GB, 0.77 GB, 1.47 |
| `hz-pooled-cf0-n30k` | 4.88 GB, 3.07 GB, 1.59 | 1.27 GB, 0.71 GB, 1.80 |
