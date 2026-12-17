# 9z pilot (2026-12-16, cleverly-tmle main 7deec9b9, after parts 2 and 3)

Re-baseline of X158-F9 on the cloud machine (4 cores, BLAS one thread, unloaded), L0 learners,
the X158 routes `rows/X142/X158-scale/dose_routes.py`.

| cell | wall s | learner s | peak above prepared data |
| --- | ---: | ---: | --- |
| curve 10k x 100, default bins (harness, profiled) | 132 | 3 | 1.37 GB (50 designs) |
| MSM 10k x 100, default bins (harness, profiled) | 34 | 6 | 1.04 GB (38 designs) |
| curve 5k x 100, default bins / 17 bins (tracemalloc) | | | 1,226 / 1,181 MB |
| MSM 5k x 100, default bins / 17 bins (tracemalloc) | | | 581 / 335 MB |
| MSM 20k x 20, default bins (tracemalloc) | | | 2,894 MB (about 250 designs) |

Profile, curve at 10k: 115 s of 132 in `cross_fit_companion.predict_all`. Of that, 83 s is
`CausalData.RowDesign._gather`, 37,460 calls (one per node design per fold, each re-gathering
the fold's held-out covariates), and 27 s is `np.vstack` of the gathered blocks. The density's
long expansion is now 3.8 s (part 2), the node pass 9.5 s.

Profile, MSM at 10k: 22 s of 34 in `predict_all`, 10,090 `predict_design` calls: 16.6 s of
`_gather`, 5.7 s of per-call learner cost. Density 6.9 s.

Peak sites (`peaksite.py`, a probe that snapshots at the largest traced point it sees):

- curve 5k x 100: the stacked chunk at `_nuisance.py:1539` (`np.vstack` of
  `_STACKED_ROWS = 200,000` rows at 356 columns, 543 MB) beside its list of gathered blocks;
  the peak, 1.2 GB, is about twice the chunk. The chunk is fixed in rows, so its bytes do not
  grow with n but are 40 designs at 5k.
- MSM 20k x 20: `MSMSet.evaluate` (`msm.py:1319-1337`): the `(n, K, p)` node design stacked from
  its list of `K` per-node `(n, p)` designs, and the `(n, K)` clever weights and their massed
  copy. For `MSM.linear` every row of a node's design and weight is the same.

## 100k x 100 at 17 bins (plan rev 2 re-baseline, same main)

Harness cells `rb-msm-b17.json` and `rb-curve-b17.json` (L0, one BLAS thread, unloaded), records in
`out/`:

| route | wall s | learner s | peak above prepared data | designs (284.8 MB) |
| --- | ---: | ---: | ---: | ---: |
| MSM | 260 | | 7.92 GB | 27.8 |
| curve (direct, `max_memory_bytes` 14e9) | 1,155 | 17 | 6.39 GB | 22.4 |

Peak sites:

- `peak2.py curve_direct 100000` (a thread samples traced memory every 0.5 s and snapshots each
  new maximum): the curve's peak is the density's hazard table, 5.9 GB at `density.py:1600`
  (`_long_expansion`), 10.8 s into the fit. With `density_bins=17` the grid has 40 bins (39
  hazards), 20.8 records per row, 356 + 39 columns per record.
- The curve's preflight at R0: 1,824 nodes (rules of 1,216 and 608), held node predictions
  1.46 GB; `node_memory` 4.31 GB.
- `peaksite.py curve 30000 100 17`: traced peak 1.75 GB; at prediction time the stacked chunk
  (538 MB vstack plus 434 MB of blocks).
- `peaksite.py msm 30000 100 17`: traced peak 2.21 GB, after the predictions (the probe at
  prediction time saw 0.60 GB, mostly `MSMSet.evaluate`'s stacking): the targeting arrays.
