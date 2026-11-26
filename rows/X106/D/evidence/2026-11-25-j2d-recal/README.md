# X106 D: J2d continuous-family refit

Why: part D's in-place hazard table (D1a) lowers binned peaks, and on current main both continuous
routes' counts and peaks have moved since the J2d calibration (the refined grid counts more bins
than declared: 5 count 12 to 15, 20 count 31 to 48 binned and 31 to 41 index). Index peaks are equal
on main and candidate (`compare.py main-2000.jsonl grid-2000.jsonl`). The shipped constants read
0.36 to 1.22 on index cells at n 2,000 and down to 0.62 on binned `sdr_continuous` (on main's own
`main-2000.jsonl` rows as well: a live main defect independent of part D).

Runs:
- `runs.sh` (Sonnet runner, candidate `d0710026`, `candidate-head.txt`): every rev 9 J2d case of the
  continuous non-classifier families that completed (`cases-N.json`), `grid-N.jsonl`: 747 rows
  (732 unique cells) plus one run with no row; n 20,000 `sdr_mtp T 8 R 4 F 10 B 320 index` was OOM-killed on the 16 GB runner and
  `... R 1 ...` was refused by the runner's free-memory check.
- `runs-band-on.sh` (this thread, candidate `band-on-head.txt`, `4e4ce74db`): the band-on twins of
  the band cells. The commits between `d0710026` and `4e4ce74db` touch only the dose-response code
  and the liblinear route, which no grid cell uses, so the grid's peaks are unaffected.
- `main-2000.jsonl`: the n 2,000 cases on main `6e5779da` (`main-head.txt`), for the comparison
  (partial run, stopped once the comparison was made).
- `liblinear-readings.jsonl`: `../2026-11-25-impl/j2d.py` with the refitted constants.

Fit:
- `recal.py recal-input.jsonl`: rev 9's final fit input with the four families' rows replaced by
  the candidate rows (`recal-input.out`). Dropped and not replaced: the two cells without a candidate
  row, and 74 rev 9 rows of default-bin-count cases (`g5`, `g20b`, `big`) that route to the
  classifier families on current code. Their current rows read 1.33 to 1.60 against the unchanged
  classifier constants, all in range (`classifier.out`).
- Refitting rev 9's own input with rev 9's settings reproduces the shipped constants exactly.
- `J2D_MARGIN=1.35 J2D_RELATIVE=<the six continuous families> J2D_CEILING=3.5
  J2D_CEILED=<the four families> fit.py constants-candidate.json recal-input.jsonl > fit.out`.
  The ceiling is new: without it the relative objective leaves index cells at 20k reading 3.57 and
  3.69, above `FACTOR` 3.5 (`fit-no-ceiling.out`); with it the program is feasible (3.0 is not,
  `fit-ceiling-3.0.out`). Only the four families change. On the four families' fitted cells the
  3.5 bound is now enforced, not measured, and no held-out cell sits where it binds (index at 20k).
  That the index route cannot be fitted below a 3.2 ceiling says the term set fits the current
  index route poorly: a limitation, not a defect of this refit.
- `extbox.py constants-candidate.json recal-input.jsonl > extbox.out`: fitted bounds (binned bins 12
  to 320, index 31 to 394 as counted now); floor check none.
- `band_check.py`: band off 1.36 to 2.97, band on 1.54 to 3.30, floor 1.32 passes.

Result (`predicted_bytes` at one job over peak, four families): fitted 1.35 to 3.50, held-out
(`bins_check`, `dens_check`) 1.35 to 1.59; `gap` (default learner library) 0.74 and 0.89.
Copied to cleverly-tmle `tests/diagnostics/x106_j2d_memory/` (`constants.json`, `extbox.out`).

Follow-ups (not part D): every other family's evidence (`ltmle`, `sdr`, `ipsi`, `hazard_*`, the
classifier families at n 2,000, and their `gap` rows) dates from the rev 9 runs, and main has moved
since; a sample of those cells should be rerun on current main and only moved families refitted.
The default-library `gap` cells now read 0.74 and 0.89 (were 0.94 and 0.97); two cells of one shape
measure that path, so it needs a probe at B 320 or n 20,000. The refitted constants must not reach
main without D1a (on main they read 0.71 to 1.07 on fitted `ltmle_continuous` cells); they ship in
the same pull request.
