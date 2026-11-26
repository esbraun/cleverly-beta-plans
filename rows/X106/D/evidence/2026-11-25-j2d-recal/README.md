# X106 D: J2d continuous-family refit

Why: part D's in-place hazard table (D1a) lowers binned peaks, and on current main the index
route's counts and peaks have moved since the J2d calibration (20 declared bins count 35 on the
refined grid; index peaks are equal on main and candidate, `compare.py main-2000.jsonl
grid-2000.jsonl`), so the shipped constants read 0.36 to 1.22 on index cells at n 2,000.

Runs:
- `runs.sh` (Sonnet runner, candidate `d0710026`, `candidate-head.txt`): every rev 9 J2d case of the
  continuous non-classifier families that completed (`cases-N.json`), `grid-N.jsonl`. 746 of 747
  cells; n 20,000 `sdr_mtp T 8 R 4 F 10 B 320 index` was OOM-killed on the 16 GB runner and
  `... R 1 ...` was refused by the runner's free-memory check.
- `runs-band-on.sh` (this thread, candidate `band-on-head.txt`): the band-on twins of the band cells.
- `main-2000.jsonl`: the n 2,000 cases on main `6e5779da` (`main-head.txt`), for the comparison.
- `liblinear-readings.jsonl`: `../2026-11-25-impl/j2d.py` with the refitted constants.

Fit:
- `recal.py recal-input.jsonl`: rev 9's final fit input with the four families' rows replaced by
  the candidate rows (`recal-input.out`); the two cells without a candidate row are dropped.
- Refitting rev 9's own input with rev 9's settings reproduces the shipped constants exactly.
- `J2D_MARGIN=1.35 J2D_RELATIVE=<the six continuous families> J2D_CEILING=3.5
  J2D_CEILED=<the four families> fit.py constants-candidate.json recal-input.jsonl > fit.out`.
  The ceiling is new: without it the relative objective leaves index cells at 20k reading 3.57 and
  3.69, above `FACTOR` 3.5; with it the program is feasible (3.0 is not). Only the four
  families change.
- `extbox.py constants-candidate.json recal-input.jsonl > extbox.out`: fitted bounds (binned bins 12
  to 320, index 31 to 394 as counted now); floor check none.
- `band_check.py`: band off 1.36 to 2.97, band on 1.54 to 3.30, floor 1.32 passes.

Result (`predicted_bytes` at one job over peak, four families): fitted 1.35 to 3.50, held-out
(`bins_check`, `dens_check`) 1.35 to 1.59; `gap` (default learner library) 0.74 and 0.89.
Copied to cleverly-tmle `tests/diagnostics/x106_j2d_memory/` (`constants.json`, `extbox.out`).
