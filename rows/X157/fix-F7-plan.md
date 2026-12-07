# X157-F7 fix plan, rev 1: the IPSI worker term at wide histories

Finding: [X157-F7](../../external-review/library-audit-2026-12-06/findings/X157-F7.md) (major).
Hot file: `src/cleverly/longitudinal/_memory_guard.py` (owner X163); calibration generator
`tests/diagnostics/x106_j2d_memory/generate.py`, records from plans X106 rev 9 to 11
(`rows/X106/J2/evidence/2026-11-19-j2d/rev9/` at plans `b0e199f`, archived).

## Diagnosis

The worker term is `min(j, F) w(F) draw + j WORKER + HELPER`. For IPSI, `w(F)` is the largest
measured share over the calibration rows (`coldterm.py`): (3, 0.81), (5, 0.85), (10, 1.39),
(20, 0.94), from n = 20k and 100k on the calibration family's histories (`FITTED["ipsi"]`
width range). The audit shape (100k x 100 baseline + 10 per node x 5 nodes, 155 design columns,
censoring) lies outside the fitted width, so the guard extrapolates: predicted 16.4 GiB at
`n_jobs=4` against a measured whole-tree peak of 6.47 GB, a ratio of 2.7 (the calibration's own
margin column reads 1.35 to 1.73). The serial prediction (2.0 GiB against 1.75 GB) is sound.

Two readings, to settle by measurement before any code change:

1. The share is not flat in width: a worker holds a fold's copy of the narrow arrays, whose bytes
   grow more slowly than the design, so `w` measured on narrow histories overstates a wide one.
2. The 10-fold point 1.39 is an outlier of the calibration (its 5- and 20-fold neighbours read
   0.85 and 0.94); the guard should not take a single high point as the family's share.

## Measurement (this thread, cloud, L0 learners, minutes per cell)

Cold-worker footprint with the X106 harness method (`coldworkers` rows: children and parent
parts, traced draw at `n_jobs=1`), IPSI at F = 5, 10, 20, `n_jobs` 2 and 4, n = 20k and 100k, at
three widths: the calibration's, 55 and 155 columns. Three repeats per cell; whole-tree PSS
recorded beside the guard's prediction. Records go to `rows/X157/guard/`.

## Fix (after the measurement, reviewed)

- If (1): give the IPSI worker term a width-aware share (fitted from the new rows by the same
  max-over-rows rule), regenerate the literals with `generate.py`, extend `FITTED["ipsi"]` width
  to the measured range.
- If (2): re-measure the 10-fold point and regenerate; no model change.
- Either way the acceptance test: at the audit shape the prediction lies between the measured
  peak and the peak times the guard's margin (1.35 to 1.75), at `n_jobs` 2 and 4; serial
  predictions unchanged; `tests/unit/test_longitudinal_memory_guard.py` regenerates cleanly.

Coordinate with X163 (hot-file owner) before the code change. Study moved: none (a guard
calibration; no estimate changes).
