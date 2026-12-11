# X157-F7 fix plan, rev 4: the parallel IPSI memory prediction

Finding: [X157-F7](../../external-review/library-audit-2026-12-06/findings/X157-F7.md) (major).
Hot file: `src/cleverly/longitudinal/_memory_guard.py`. X163 confirmed (2026-12-07) it has no
change there, and no open cleverly-tmle PR touches it or `tests/diagnostics/x106_j2d_memory/`.
X137's pooled refit (`d5efb460`, `e5b33c35`, merged) changed the guard and `generate.py` but not
IPSI's literals. X137 part 2a (`618890fe`) and part 4 (`7da5be38`) did change what IPSI and SDR
use in the parallel term (node-wise refits and retained records), without a guard refit, so the
archived J2d calibration rows no longer describe the shipped code (drift anchor, rev 4). The fix
branch starts from main `a1d96b03` or later. X137 and X168 are told before the code change.
Calibration: archived `coldterm.py`, `workers.py`, `coldworkers.py` and records at plans
`b0e199f`, `rows/X106/J2/evidence/2026-11-19-j2d/rev9/`. Reviews: `fix-F7-plan-review-1.md`
(revise), `fix-F7-plan-review-2.md` (approve with changes); every finding of both is taken.
Rev 4 (2026-12-11) adds "Run 2 and the route" from run 2's records (`guard/records/`, 95/95
ok at main `a1d96b03`) and updates Acceptance and the regeneration chain. Its Opus review
(approve with changes, no blockers) asked for a direct drift attribution, a growth check above
100k, more audit repeats and a unique fit; run 3 (`guard/records-run3/`) and the fit changes
below take every finding.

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

## Run 2 and the route (rev 4)

Run 2: 95 of 95 cells ok at main `a1d96b03` (4 cores, 15 GB, about 3.1 h), records in
`guard/records/`. Ratios below are `predict()` / G unless stated.

**What the current table does.** IPSI F 10, 100k: 1.4 to 1.5 at j 1, 1.9 to 2.6 at j 2, 2.1 to
2.45 at j 4. Audit cell (3 repeats): 3.20 at j 2, 3.09 to 3.15 at j 4 (G 5.23 to 5.34 GiB,
predicted 16.49 GiB). SDR F 10, 100k: 2.80 at j 2, 3.32 at j 4. **The current table is also
unsafe**: IPSI 20k F 20 reads 1.17 to 1.18 at width 20 and 1.24 to 1.28 at width 55 (j 2 and 4),
under the 1.29 floor. So F7 has a safety side as well as the sharpness side.

**Drift anchor.** The archived IPSI T 8 F 10 100k j 4 cold cell (the calibration shape) reads
G 3.17 GiB at `a1d96b03` against 4.89 GiB in November. Run 3 split the drop by rerunning the
archived cells on the pre-X137 code (`86cadf0c`, the parent of `618890fe`) with today's
libraries and box (`guard/records-run3/pre-x137.jsonl`):

| cell (100k, F 10, T 8) | November | pre-X137 code today | `a1d96b03` |
| --- | --- | --- | --- |
| IPSI j 1 (G; traced) | 0.817 GB; 780 MB | 0.861 GB; 783 MB | not rerun |
| IPSI j 4 (G) | 5.25 GB | 4.63 GB | 3.41 GB |
| SDR j 2 (G) | 3.37 GB | 3.02 GB | 2.08 GB |

Serial reproduces (traced 0.4%). In parallel the code accounts for most of the drop (IPSI j 4
4.63 to 3.41 GB, a factor 1.36; SDR j 2 1.45), and the environment (libraries, box) for the rest
(1.13 and 1.12), which is above the review's 5% bar. So the archived rows are superseded for the
code part only: an archived row is dropped where run 2 measured its family, fold count and n
again, and every current-code row at an anchor shape is held to the safety rule a second time
with G multiplied by the largest environment ratio, 1.134 (the `drift` rows of `fit.out`; they
read 1.44 to 1.67, so none binds). Kept instead, the archived rows would bind the audit cell at
2.20 at j 2 while describing code that no longer ships.

**Cause 6 (new): a fixed per-call overhead carried as a multiple of the draw.** The share's w and
m are multiples of the draw, fitted on rows at 5k and 20k where a fixed per-call overhead (the
fold plan, the pickled design sent to each worker, loky's per-call state) is a large share of
the draw. Applied at 100k, where the draw is 5 times larger, that overhead is multiplied with it.
Run 2 shows it: per draw, the excess over the started workers is much higher at 20k than at
100k at the same F and j, and a per-F intercept fitted across n reads about 0.3 GiB at F 5 and
10 and 0.66 to 0.85 GiB at F 20. No single per-draw (F, w, m) meets both the floor at 20k and
the sharpness target at 100k: refitted from the same rows with the fixed term held at 0, the
audit cell reads 3.02 at j 2 (control (a) below).

**Attribution at the audit cell, j 4** (excess 16.49 - 5.3 = 11.2 GiB):

- Cause 1 (warm 1.39 point): a cold refit without the fixed term returns w = 1.36, m = 1.72 at
  F 10, close to the warm point, because the 20k rows now demand that much per draw. Its own
  share is small once cause 6 is separated; the warm rows still leave the fit (rev 3).
- Cause 6: the per-F fixed term takes the audit cell from 3.1 to 1.82 (about 60% of the excess).
- Cause 3 (draw): `draw_bytes` is 1.48 GiB at the audit shape against a traced serial peak of
  0.81 GiB (1.82 times). Replacing d by the traced draw in the current formula alone would give
  about 1.83, so its share is also above 20%. It is not routed separately: w, m and c are fitted
  against `draw_bytes` itself, the quantity `predict()` multiplies, so the worker term is
  calibrated end to end, and the narrow T 8 rows (where the draw fit is accurate) and the wide
  rows (where it over-predicts) sit in the same fit. The serial over-prediction (2.0 GiB against
  0.87, safe side) is outside F7's parallel term; the review decides whether it needs a row.
- Causes 2 (width) and 5 (per j): after the refit, F 10 100k j 2 reads 1.29 to 1.36 at width 20
  and 1.57 to 1.61 at width 155; the audit target holds without a width term, so neither route
  is taken. Cause 4 (metric): P is below G on every row; safety is checked on both.

**Route taken.** A per-F fixed term c (bytes) in the worker term:

    workers = (m - 1) whole + min(j, F) w whole + c + j WORKER + HELPER

`WORKER_SHARE` becomes `(F, w, m, c)` for every family; every family other than IPSI and SDR
gets c = 0, so its prediction is unchanged byte for byte. `share()` returns `(w, m, c)`,
interpolating c like w and m (linear between points, flat below the first, last-segment slope
above the last with the largest measured value as a floor). IPSI's and SDR's points are refitted
by `guard/fit/fitshare.py`:

- Rows: every parallel (j 2, 4) row of run 2 (G and P) and the archived J2d rev 9 cold rows
  (`guard/fit/archived/`, G only, d recomputed by the current `draw_bytes`), with an archived row
  dropped when run 2 measured its family, F and n again (the drift anchor). That drops the
  archived IPSI and SDR F 10 100k rows (code-part attribution above); the environment part is
  carried by the `drift` rows. Run 3's two audit j 2 repeats and the 200k linearity cell (IPSI
  T 5, width 20, F 10, j 2) join the rows. Rows that ran on pre-X137 code: every `J2d-rev9` row
  (IPSI and SDR F 3, IPSI F 5 at 20k, SDR F 5, 7 and 20, the 5k and 20k SDR F 10 rows).
- Grid F in {3, 5, 10, 20}; SDR's archived F 7 rows are checked through `share()`'s
  interpolation, not fitted.
- Per family and F, a linear program in (w, m, c): subject to 1.35 U >= max(1.29 G, P, G) on
  every row, and the growth rule 1.35 (m + k w) >= s on every shape measured at two n, where s
  is the conservative slope of G in d (largest G at the larger n minus smallest G at the smaller
  n, over the difference of the draws), with m >= 1 and w, c >= 0. First minimise the largest
  ratio over the rows (the 200k linearity cell is held to safety but not to this objective),
  then, at that ratio, minimise c (the term that does not grow with n), then m, then w, so the
  point is unique. w and m are rounded up to 3 decimals and c up to a whole MiB, which keeps
  every constraint. The growth rule binds only at IPSI F 20 (w 0.743 to 1.083).

Result (`guard/fit/fit.out`):

| family | F | w | m | c (MiB) |
| --- | --- | --- | --- | --- |
| ipsi | 3 | 0.388 | 1.497 | 0 |
| ipsi | 5 | 0.557 | 1.000 | 102 |
| ipsi | 10 | 0.700 | 1.000 | 453 |
| ipsi | 20 | 1.083 | 1.000 | 727 |
| sdr | 3 | 0.186 | 1.715 | 0 |
| sdr | 5 | 0.172 | 2.420 | 0 |
| sdr | 10 | 0.603 | 1.000 | 359 |
| sdr | 20 | 0.254 | 5.303 | 0 |

- Safety: every row (93, of which 67 at current code, plus 3 `drift` rows) at least 1.290 on G
  and above P. The former IPSI 20k F 20 rows now read 1.41 to 1.67.
- Growth above 100k: the 200k linearity cell (IPSI width 20, F 10) reads G 1.42 GiB at j 1
  (twice the 100k reading) but 2.75 GiB at j 2, against about 2.8 GiB at 100k: the parallel
  excess did not grow with n there, and the cell reads 2.24. The review's concern (the ratio
  decaying toward 1.16 to 1.2 above 100k) is not borne out at this shape; the growth rule keeps
  the slope covered where it is measured.
- Sharpness: the audit cell reads 1.93, 1.96 and 1.97 at j 2 (3 repeats; run 3's two repeats
  measured G 3.14 and 3.16 GiB against run 2's 3.21) and 1.81 to 1.84 at j 4 (predicted about
  9.7 GiB, admitted at `max_memory_bytes=15e9`). That misses the 1.94 target by 0.03 at j 2:
  the fit is minimax, so 1.97 is the lowest largest ratio any (w, m, c) at F 10 reaches while
  the 20k narrow rows stay at 1.29. Acceptance leaves this to the implementation review. The
  current table reads 3.09 to 3.27 there.
- SDR F 10 100k: 1.64 at j 2, 1.84 at j 4.
- Single-n points: SDR F 5 and F 20 were measured at 20k only, so c is not identified there and
  the fit puts it at 0 with a large m (2.42, 5.30). That over-predicts above 20k (every term
  grows with the draw), so it is safe and loose; the same holds for the extrapolation above F 20
  (SDR F 30: m 9.61). Both predict less than the current table at every measured row. A 100k
  SDR F 20 cell would tighten them; it is not needed for safety and is left for after 0.2.11.
- A per-j fixed term (c0 + min(j, F) c1, `fit/trial_cj.out`) lowers the largest ratio only at
  SDR F 10 (1.84 to 1.67) and IPSI F 10 (1.972 to 1.966); the audit target is not reached
  either way, and the extra column would change every family's schema, so c stays one term.

**Mutation controls** (tests pinned from the records, on live `predict()`):

- (a) cause 6: the same fit with c held at 0 (IPSI F 10 w 1.450, m 1.549) puts the audit cell
  at 3.09 at j 2, failing the sharpness witness (at most 2.0).
- (b) safety: the current table (IPSI F 20 point 0.94, 2.46, no c) reads 1.17 at IPSI 20k F 20
  width 20 j 4, failing the 1.29 safety witness.
- (c) the fixed term dropped from `predict()` while keeping the new (w, m): IPSI 20k F 20 j 2
  reads 0.97 and SDR 20k F 10 j 2 0.96, failing the safety witness (an under-prediction, so a
  guard that loses c is caught).
- Hand-pin witnesses for `share()` with c: SDR F 7 (interpolated c 143.6 MiB), SDR F 15 and
  F 30 (c floored at 359 MiB), IPSI F 30 (c 1001 MiB by the last-segment slope).
- A test reruns `fitshare.py`'s fit on the copied records and checks stage 1's largest ratio and
  c against the shipped literals within tolerance, and that the shipped literals meet every
  constraint; a test builds each record row's fit from `cases.py` and asserts live
  `predict()` / G is at least 1.29 and above P with the shipped table.

## Fix routes considered (rev 3)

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
- One deliberate-mutation control per route taken, each pinned from the new records (rev 4: the
  fixed term, controls (a) to (c) in "Run 2 and the route").
- Families other than IPSI and SDR keep their literals unless route 5 is taken. If the share
  rises with width, the other families are suspect at wide shapes, and a finding is filed for
  them.

## Regeneration chain

Rev 4: `guard/fit/fitshare.py`, run 2's `records.jsonl`, run 3's `current.jsonl` and
`pre-x137.jsonl`, and `guard/fit/archived/` copied byte for byte into
`tests/diagnostics/x106_j2d_memory/x157/`; `worker-share.json` rewritten from the fit (IPSI,
SDR) with c = 0 added for the other families; `generate.workers()`, the literal writer,
`_written_out` and `_mutated_share` take the 4-tuple; literals regenerated by `generate.py`
(never edited by hand); the hand pins `SHARES[...]` in
`tests/unit/test_longitudinal_memory_guard.py` updated and the c witnesses above added; the
docs' (F, w, m) table gains c, and the "92 parallel runs ... 1.29 to 1.94" sentence is recounted
from the new rows, with the binding rows named and the pre-X137 rows marked;
`python -m tests.docs_impact` and `nox -s docs` run. Any later refit of IPSI's or SDR's draw
(`draw_bytes`) reruns `fitshare.py`, because w, m and c are multiples of and offsets to that
draw. Study moved: none (a guard calibration; no estimate changes; no provenance entry).

The draw over-prediction at wide censored shapes (cause 3: `draw_bytes` 1.48 GiB against a
traced 0.81 GiB at the audit shape) is on the safe side and is left to its own row after
0.2.11.
