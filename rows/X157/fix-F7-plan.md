# X157-F7 fix plan, rev 2: the parallel IPSI memory prediction

Finding: [X157-F7](../../external-review/library-audit-2026-12-06/findings/X157-F7.md) (major).
Hot file: `src/cleverly/longitudinal/_memory_guard.py`. X163 confirmed (2026-12-07) it has no
change there, and no open cleverly-tmle PR touches it or `tests/diagnostics/x106_j2d_memory/`.
Calibration: archived `coldterm.py`, `workers.py` and records at plans `b0e199f`,
`rows/X106/J2/evidence/2026-11-19-j2d/rev9/`. Review 1: `fix-F7-plan-review-1.md` (revise; every
finding is taken below).

## Diagnosis

Rechecked at cleverly-tmle main `bcaa3232`: the figures match the finding. At the audit shape
(IPSI, n 100k, T 5, 3 tilts, F 10, width 155, censored) the draw is predicted at 1.593 GB, and
the prediction is 2.00 GiB serial and 16.41 GiB at `n_jobs=4` against a 6.47 GB whole-tree PSS
peak. The `n_jobs=4` worker term is

    (m - 1) d + min(j, F) w d + j WORKER + HELPER
    = 0.96 x 1.593 + 4 x 1.39 x 1.593 + 4 x 240 MiB + 64 MiB = 1.53 + 8.86 + 1.07 = 11.46 GB.

With d and m held, a ratio of 1.75 needs w <= 0.66; w = 0.90 still reads 2.07x; w = 0 gives
5.66 GB, under the peak. So no single repair of w closes the finding, and the excess must be
apportioned between w, m, d and the worker baseline. Candidate causes, each to be measured:

1. **Respawned-worker artefact (named defect).** IPSI's 10-fold w = 1.39 comes from the warm rows
   (`workers-f10-100k`, `workers-conc-100k`) with `new_workers` 2 to 4. `workers.py` takes
   `peaks[pid] - idle.get(pid, 0)`, so a worker loky started during the fit counts its whole RSS,
   import baseline included, and the guard adds `WORKER_BYTES` for it again. Corrected, the row
   reads about 1.06; the cold rows at that shape read 0.94 (j 4) and 1.04 (j 2); the largest
   cold IPSI w at F 10 is 1.17. SDR's 10-fold 1.52 comes from the same warm rows and is fixed
   by the same correction (it is in scope here, not left silently).
2. **Width.** Every worker-share row is T 8, 2 regimens, 2 baseline columns, uncensored: narrow.
   A worker's share may fall with width (folds hold narrow arrays, or memmapped inputs shared
   with the parent).
3. **Draw extrapolation, multiplied.** The worker term multiplies the *predicted* draw by about
   6.5, while the calibration's ratios use the *traced* draw. Width 155 > 143 and censoring are
   outside the draw fit; the serial reading (2.15 GB predicted against about 1.21 GB above the
   data) suggests `draw_bytes` already over-predicts here.
4. **Metric.** The calibration sums child RSS (shared library pages counted per worker); the
   audit measured whole-tree PSS.
5. **Peaks do not coincide.** w falls with j (20k F 10: 1.17 at j 2, 0.94 at j 4), but the model
   takes the largest w times `min(j, F)` and m from a different row.

## Measurement

A run-only runner thread (Sonnet medium), from a brief and script this thread writes; serial, one
run at a time, on a 4-core 15 GB cloud box. Script: `rows/X157/guard/measure.py`, extending the
archived `workers.py` method, with the respawn correction (a worker with no idle reading takes
the median idle RSS of the others as its baseline). Every cell records: parent and child RSS,
PSS and USS at the peak sample (PSS from `smaps_rollup`, sampled every 100 ms or more, checked
not to move the peak on one cell), a `respawned` flag, the traced draw at j 1, `draw_bytes`, and
`predict()`'s parts (d, m, w, worker and helper terms).

Cells (IPSI unless stated; 1 repeat, 3 at the audit cell and the F 10 cells):

- Width ladder at the audit's T 5, 3 tilts, censored: widths about 20, 55, 155; n 20k and 100k;
  F 5, 10, 20; j 1 (traced draw), 2, 4. F 5 at 20k is skipped.
- One-factor checks at width 155, n 100k, F 10, j 4: uncensored; 2 tilts.
- The exact audit cell through the harness (`rows/X157/probes/ipsi_route.py`, 100k, F 10, j 4).
- SDR: its archived 10-fold warm cells rerun cold, j 2 and 4.

About 100 runs, 4 to 6 h. Cells whose prediction exceeds the budget run with
`max_memory_bytes` set above the prediction. Records go to `rows/X157/guard/records/`.

## Fix (after the measurement; plan rev 3 names the route and is reviewed)

The measurement decides which of 1 to 5 carry the excess. Routes, alone or together:

- Recompute (F, w, m) for IPSI and SDR from cold rows plus respawn-corrected warm rows (1).
- A width-aware worker share (2), with `WORKER_SHARE`'s schema, `share()`'s signature and
  `generate.workers()` changed to match.
- A draw repair at wide or censored shapes (3), held to the X106 draw-fit acceptance (at least
  1.35 times the traced peak on every fitted cell). `FITTED["ipsi"]` is extended only by new
  draw cells that pass that fit, never by worker rows; censoring stays outside the fitted box and
  the audit shape keeps reporting as an extrapolation.
- Worker terms taken at each j from that j's own rows rather than the max over j (5), if the
  data show it.

## Acceptance

- Safety: `predicted >= measured` on every row, the 92 archived parallel rows (respawn-corrected)
  and every new row, at j 2 and 4, against both metrics: the calibration's RSS-adjusted footprint
  and the whole-tree PSS rise over the pre-fit baseline. The lowest documented parallel ratio
  (1.29) is not lowered.
- Sharpness, a reported target: at the audit cell the ratio is at most 1.94 (the calibration's
  documented upper end) on the same metric, at j 2 and 4. If the safety rule cannot be met with
  it, rev 3 says so and Opus review decides.
- `MARGIN`, `FACTOR`, `MAX_JOBS`, `WORKER_BYTES` and `HELPER_BYTES` do not move.
- A deliberate-mutation test: a share that ignores width (or the narrow-width w used at width
  155) fails a wide-width witness pinned from the new records.
- Families other than IPSI and SDR keep their literals; SDR changes only through cause 1.

## Regeneration chain

New `coldterm` script and records in plans, copied byte for byte into
`tests/diagnostics/x106_j2d_memory/`; literals regenerated by `generate.py` (never edited by
hand); the hand pin `SHARES[("ipsi", 30)]` in `tests/unit/test_longitudinal_memory_guard.py`
updated (`share()` floors F > 20 at the largest measured point, so the corrected 10-fold point
moves those too); the docs' (F, w, m) table and the "92 parallel runs ... 1.29 to 1.94"
sentence regenerated; `python -m tests.docs_impact` and `nox -s docs` run. Study moved: none (a
guard calibration; no estimate changes; no provenance entry).
