# X181 audit evidence for X143: diagnostic plots at scale

Audit row X181 (diagnostic plots), cleverly-tmle main `4e57880a`, 4 cloud cores. Probe
`external-review/library-audit-2026-12-06/evidence/X143/X181-scale/p03_scale.py` (plus `p11_balance_time_profile.py` and `p12_balance_flagged_height.py` beside it): one fit per block on the
harness's data (`point`, binary outcome, p = 100 or 300, 355 encoded columns at p = 100;
`longitudinal`, 5 nodes, 100 baseline plus 10 time-varying per node) with the harness's L0
learners, then each plot timed in the same process. Peak memory is the process RSS above its
level before the plot, sampled every 0.05 s (psutil). These are single runs, not the harness's
warm medians: they are read against the plot thresholds (30 s, 1 GB) where the margins are wide.

## Cells

| fit | plot | draw s | peak above, MB | note |
| --- | --- | ---: | ---: | --- |
| point ATE, n 100k, p 100, 5 folds, `repeats=3` (fit 19 s) | `overlap` | 0.06 | 2 | |
| same | `balance(result)` | 11.7 | 876 | under thresholds; the cost is `covariate_balance` |
| same | `calibration` | 5.1 | 68 | first call builds the nuisance report |
| same | `influence` (every row) / `max_points=2000` | 0.02 / 0.02 | 0 | PNG 0.06 MB, SVG 0.05 MB |
| same | `repeats`, `result.plot()` | 0.02, 0.04 | 0 | |
| point ATE, `cross_fit=False`, `n_bootstrap=50` (fit 65 s) | `bootstrap` | 0.02 | 0 | |
| point ATE, Super Learner of two classifiers (fit 160 s) | `learners`, `calibration` | 5.4, 0.02 | 68, 0 | |
| point ATE, n 100k, **p 300** (fit 20 s) | `balance(result)` | 36.9 | 2,594 | `covariate_balance` alone 36.5 s and 2,595 MB; `balance(table)` 0.34 s |
| LTMLE always/never, n 100k, p 100, `n_folds=2` (fit 58 s) | `overlap`, `weights` | 0.45, 0.21 | 2, 1 | |
| same | `balance(result)` | **162.2** | **3,401** | finding X181-F4; `covariate_balance` alone 141 s, 3,371 MB; `balance(table)` 1.8 s |
| same | `calibration`, `influence`, `result.plot()` | 2.1, 0.02, 0.04 | 0 | |

Saving each figure (PNG at 100 dpi, SVG) took at most 1.0 s and wrote at most 0.42 MB in every
cell.

## Chokepoints

- **`covariate_balance` over time (scope: "full-length masks per stratum and covariate"):
  reproduced, and above the plot thresholds at R0.** 141 s and +3.4 GB at 100k x 100 for a 5-node
  fit (37,145 table rows). cProfile at n = 20k: 19.5 s of 31 s in `_cells`
  (`sensitivity/balance_time.py:680`, about 149,000 masked moment passes) and 10.8 s in the time
  null bands (`_balance_time_bands.py:339`, `_balance_bands.py:595`). Growth from 20k to 100k is
  about linear (31 s to 141 s). Filed as X181-F4 (major) with its fix-table entry pointing here.
- **Point `covariate_balance` (scope: three X copies and four masked moment passes per
  covariate): reproduced, under the thresholds at p = 100, above them at p = 300.** 11.7 s and
  +0.88 GB at 100k x 100; 36.5 s and +2.6 GB at 100k x 300 (about p^1 in time, p^1.1 in memory).
  Not a finding at the reference size; the X143 fix (blocked weighted reductions) covers it.
- **`plotting.balance` height (scope: about 135 in tall at p 500 with weak weighting):
  reproduced in form.** Height is 0.27 in per drawn covariate plus 0.45 in
  (`plotting/_weights.py`, `panel_height`). With a constant treatment model at p = 100 (92 of
  100 covariates above the threshold after weighting) the unpaged figure is 26.7 in tall and draws
  in 0.8 s; PNG at 300 dpi 0.9 s, 0.7 MB. At 300 flagged covariates it would be about 81 in. Drawing
  and saving stay cheap, so this is a readability matter only; `page=` caps it at
  `max_covariates` rows, as documented.
