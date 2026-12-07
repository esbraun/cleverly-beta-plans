# X157-F7 fix plan, rev 3: the parallel IPSI memory prediction

Finding: [X157-F7](../../external-review/library-audit-2026-12-06/findings/X157-F7.md) (major).
Hot file: `src/cleverly/longitudinal/_memory_guard.py`. X163 confirmed (2026-12-07) it has no
change there, and no open cleverly-tmle PR touches it or `tests/diagnostics/x106_j2d_memory/`.
X137's pooled refit (`d5efb460`, `e5b33c35`, merged) changed the guard and `generate.py`; the
IPSI figures are unchanged (node-wise fit), and the fix branch starts from main `530661c9` or
later. X137 and X168 are told before the code change.
Calibration: archived `coldterm.py`, `workers.py`, `coldworkers.py` and records at plans
`b0e199f`, `rows/X106/J2/evidence/2026-11-19-j2d/rev9/`. Reviews: `fix-F7-plan-review-1.md`
(revise), `fix-F7-plan-review-2.md` (approve with changes); every finding of both is taken.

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

1. **Warm-row artefact (named defect).** IPSI's 10-fold w = 1.39 comes from the warm rows
   (`workers-f10-100k`, `workers-conc-100k`), where loky replaced 2 to 4 workers during the fit
   (its leak check restarts a worker that grew 300 MB between tasks). `workers.py` counts a
   replaced worker's whole RSS with no idle reading, so its import baseline is counted twice
   once the guard adds `WORKER_BYTES`. The cold rows at that shape read 0.94 (j 4) and 1.04
   (j 2); the largest cold IPSI w at F 10 is 1.17. SDR's 10-fold 1.52 comes from the same warm
   rows. A respawn is a real cost a user call pays, so the fix is not to subtract it: the warm
   rows leave the fit, and the cold method (one fresh process per cell, `coldworkers.py`), which
   records the whole tree including any respawned worker, is the measurement.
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

A run-only runner thread (Sonnet medium), from a brief and script this thread writes, serial, one
fresh process per run, on a 4-core 15 GB cloud box. Script `rows/X157/guard/measure.py` extends
`coldworkers.py`. Every run records:

- the children's whole footprint at the peak sample, as RSS, PSS and USS, and the guard-convention
  footprint: children minus `j*WORKER_BYTES + HELPER_BYTES` (the calibration's metric, named
  **G** below);
- the parent's RSS, PSS and USS at that sample, and the whole-tree PSS rise over the pre-fit
  baseline (named **P**);
- a respawn count (worker pids seen minus j) and the number of processes alive at the peak;
- the traced draw (tracemalloc, j 1 cells), `draw_bytes`, and every `predict()` part (d, m, w,
  worker and helper terms);
- whether the fit is admitted at the default budget and at `max_memory_bytes=15e9`;
- versions (cleverly commit, numpy, scikit-learn, joblib/loky, Python) and the box (cores, RAM).

PSS from `smaps_rollup` is sampled every 100 ms; the audit cell runs once more at 20 ms to check
that the coarser rate does not miss its peak.

Cells (IPSI unless stated). Width is the design's column count; the brief fixes the baseline
column count P that gives widths of about 20, 55 and 155 at T 5 with 10 time-varying columns per
node (the audit shape is P 100):

- Width ladder at T 5, 3 tilts, censored: three widths; n 20k and 100k; F 5, 10, 20; j 1, 2, 4.
  F 5 at 20k is skipped.
- One-factor checks at width 155, n 100k, F 10, at j 1 and j 4: uncensored; 2 tilts.
- The exact audit cell through the harness (`rows/X157/probes/ipsi_route.py`, 100k, F 10, j 4).
- SDR at its archived 10-fold 100k shape, cold, j 1, 2 and 4.
- Drift anchor: one archived IPSI cold cell (100k, F 10, j 4, the calibration shape) rerun, to
  show the box and library reproduce the November reading.

1 repeat; 3 at the audit cell and the F 10 cells. About 105 runs, 4 to 6 h. Run order: j 1 cells
first (they give the traced draws), then narrow to wide. Cells whose prediction exceeds the
budget run with `max_memory_bytes=20e9`. A watchdog stops a run whose tree passes 13.5 GB and
records it as `oom`. Each finished run appends one JSON record to `rows/X157/guard/records/`
and the runner pushes after each width; a restart resumes at the first cell with no record.

## Attribution

Each cause's share of the excess at a cell is the drop in `predict()` when only its input is
replaced by the measured value: w by the cell's measured share (cause 2, or 1 at F 10), m by the
measured parent multiple, d by the traced draw (3), the per-j share by that j's own reading (5),
and the comparison metric swapped from G to P (4, which changes the verdict, not `predict()`).
A route is taken only for a cause whose share is at least 20% of the audit cell's excess
(prediction minus measured peak) or whose correction is needed for safety on some row.

## Fix (after the measurement; plan rev 4 names the route and is reviewed)

The measurement decides which of 1 to 5 carry the excess. Routes, alone or together:

- Recompute (F, w, m) for IPSI and SDR from the cold rows, the warm rows dropped (1).
- A width-aware worker share (2), with `WORKER_SHARE`'s schema, `share()`'s signature and
  `generate.workers()` changed to match.
- A draw repair at wide or censored shapes (3), held to the X106 draw-fit acceptance (at least
  1.35 times the traced peak on every fitted cell). `FITTED["ipsi"]` is extended only by new
  draw cells that pass that fit, never by worker rows; censoring stays outside the fitted box and
  the audit shape keeps reporting as an extrapolation.
- Worker terms taken at each j from that j's own rows rather than the max over j (5), if the
  data show it. That changes `WORKER_SHARE`'s schema for every family, so every family's
  literals are regenerated from its own archived cold rows, and each is held to the safety rule.

## Acceptance

- Safety, end to end: `predict()` (with `draw_bytes`, not the traced draw) is at least the
  measured footprint on every row (the archived cold parallel rows and every new row, j 2 and 4)
  on both G and P, and the ratio `predict()` / G is at least 1.29 (the lowest documented
  parallel ratio) on every row. A draw repair also holds the X106 draw-fit acceptance (at least
  1.35 times the traced peak) on every fitted draw cell, the checked extensions in `extbox.out`,
  the new j 1 cells and the serial audit reading.
- Sharpness, a reported target: at the audit cell, `predict()` / G (maximum over the 3 repeats)
  is at most 1.94 at j 2 and 4, and the audit call is admitted at `max_memory_bytes=15e9`. If
  safety cannot hold with it, rev 4 says so and an Opus review decides.
- `MARGIN`, `FACTOR`, `MAX_JOBS`, `WORKER_BYTES` and `HELPER_BYTES` do not move.
- One deliberate-mutation control per route taken, each pinned from the new records: for width,
  a share that ignores width fails a width-155 witness; for the draw, the old draw fit fails the
  wide censored witness; for per-j terms, the max-over-j share fails a j 4 witness; for cause 1,
  the warm 1.39 point fails the corrected 10-fold sharpness witness.
- Families other than IPSI and SDR keep their literals unless route 5 is taken. If the share
  rises with width, the other families are suspect at wide shapes, and a finding is filed for
  them.

## Regeneration chain

New `coldterm` script and records in plans, copied byte for byte into
`tests/diagnostics/x106_j2d_memory/`; literals regenerated by `generate.py` (never edited by
hand); the hand pin `SHARES[("ipsi", 30)]` in `tests/unit/test_longitudinal_memory_guard.py`
updated (`share()` floors F > 20 at the largest measured point, so the corrected 10-fold point
moves those too); the docs' (F, w, m) table and the "92 parallel runs ... 1.29 to 1.94"
sentence regenerated; `python -m tests.docs_impact` and `nox -s docs` run. Study moved: none (a
guard calibration; no estimate changes; no provenance entry).
