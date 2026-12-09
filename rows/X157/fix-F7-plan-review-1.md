# Review 1 of the X157-F7 fix plan (rev 1)

**Verdict: revise.** The symptom is reproduced, but the diagnosis names the wrong source for the
1.39 point and leaves out the terms that set most of the excess. Neither fix branch can meet the
plan's own acceptance band. The acceptance can also be gamed on the safety side.

Checked against cleverly-tmle `bcaa3232` (current main; the finding pinned `4e57880a`).
`predict()` at the audit counts (IPSI, n 100k, T 5, plans 3, F 10, width 155, censored) gives the
same figures at HEAD:

| `n_jobs` | draw (GB) | workers (GB) | predicted |
| --- | --- | --- | --- |
| 1 | 1.593 | 0 | 2.00 GiB |
| 2 | 1.593 | 6.53 | 10.21 GiB |
| 4 | 1.593 | 11.46 | 16.41 GiB |

## Findings

1. **Blocker: the decomposition is missing, and branch (2) cannot pass the acceptance.** At
   `n_jobs=4` the worker term is `(m-1) d + 4 w d + started` = 0.96 x 1.593 (1.53 GB) +
   4 x 1.39 x 1.593 (8.86 GB) + 4 x 240 MiB + 64 MiB (1.07 GB) = 11.46 GB. The draw is 57% the
   width term (`p`: 7.33 x 155 x 8n = 0.91 GB), then `FRT` 0.41 and `RSJ` 0.21. Holding draw and
   m fixed:
   - The band "peak x 1.75" (11.3 GB) needs w <= 0.66.
   - The band "peak x 1.35" needs w <= 0.36.
   - w = 0.90, which is (2)'s outcome by interpolating 0.85 and 0.94, still predicts 13.4 GB
     (2.07x).
   - w = 0 still gives 5.66 GB, below the 6.47 GB peak. The safety side has little slack.

   *Fix:* put this budget arithmetic in the Diagnosis. State that the excess must come from w,
   m, the draw or the worker baseline, and that (2) alone leaves about 2x. Drop "If (2): no model
   change" as a way to close the finding.

2. **Blocker: the 1.39 is a measurement artefact, not an outlier.** `coldterm.py` takes the max
   over cold and warm rows. The IPSI 10-fold maximum comes from the warm rows
   (`workers-f10-100k`, `workers-conc-100k`: `worker_max` 1.07 GB / b = 1.36 to 1.38). Those rows
   have `new_workers` = 2 to 4. In `workers.py`, `per_worker = peaks[pid] - idle.get(pid, 0)`,
   so a worker that loky respawned during the fit has no idle reading and counts its whole RSS,
   import baseline included. The predictor then adds `WORKER_BYTES` again for the same baseline.
   - Less about 240 MiB, the row reads about 1.06.
   - The cold rows at the same shape read 0.94 (j4) and 1.04 (j2).
   - The largest cold IPSI w at F 10 is 1.17 (20k, j2).

   SDR's 10-fold point 1.52 comes from the same warm rows (`worker_max` about 1,000 MiB, new 1
   and 4), so it is inflated the same way.

   *Fix:* replace reading (2) with this named defect and its check. Recompute (F, w, m) from the
   cold rows, plus the warm rows corrected for respawned workers. Report SDR as well: either fix
   both, since the cause is shared, or file SDR explicitly. "Non-IPSI families must not change"
   should not silently keep a known-bad SDR point.

3. **Major: the readings are incomplete.** Add these, and design the measurement to separate them.
   - (a) **Draw extrapolation, multiplied.** The worker term multiplies the *predicted* draw by
     m-1+k·w ≈ 6.5. `coldterm.py` and the docs' "1.29 to 1.94 over 92 runs" use the *traced*
     draw. Width 155 > 143 and censoring are both outside the draw fit. The serial reading,
     2.15 GB against about 1.21 GB above the data, suggests that `draw_bytes` already
     over-predicts at this shape, and the worker term multiplies that error about 6.5 times.
   - (b) **Metric mismatch.** The calibration sums child **RSS**, including the 240 MiB idle RSS,
     much of it shared library pages, and possibly loky-memmapped inputs. The audit measured
     whole-tree **PSS**. Part of the 2.7x is RSS against PSS, not a model error. Reading (1)'s
     mechanism ("narrow arrays per fold") may actually be memmap sharing, which is the same
     metric question.
   - (c) **Peaks do not coincide in time.** The per-worker w falls with j: 1.17 to 0.94 at 20k
     F10, and 1.04 to 0.94 at 100k. The model takes the max-over-rows w (from j2) times
     `min(j, F)`, and m from yet another row.
   - (d) **The plan states the shape wrongly.** The shares were not measured over
     `FITTED["ipsi"]`'s width range. Every cold and warm row is T 8, R 2, P 2, uncensored, so the
     widths are narrow. FITTED (5..143) is the *draw* grid from `extbox.out`. Width, T, plans and
     censoring all differ between those rows and the audit shape.

4. **Major: the measurement design confounds factors and omits the decomposition outputs.**
   - Vary width at fixed T, plans and censoring. Use the audit's T 5, 3 tilts, censored, and
     P set so the width is about 20, 55 and 155.
   - Add one-factor checks at width 155: censoring off, and tilts 2.
   - Include the exact audit cell: harness `ipsi_route`, 100k, F 10, j 4.
   - For every cell, record:
     - parent and child RSS, PSS and USS at the peak instant;
     - a `respawned` flag;
     - the traced draw at j=1;
     - `draw_bytes` and the `predict()` parts.

     Report `draw_bytes`/traced and the fitted w and m separately from the end-to-end ratio.
   - PSS from `smaps_rollup` is slow on GB processes. Sample it every 100 ms or more, or check
     that the polling does not change the peak.
   - Feasibility on 4 cores and 15 GB: about 160 runs, at 2 to 10 min per 100k run (tracemalloc
     at j=1). That is about 6 to 8 h serially, and runs must not overlap.
   - Trim it: use 1 repeat everywhere, and 3 only at the audit cell and at F 10. Skip F 5 at 20k.
     Peaks are near-deterministic. The F 20 j 4 width 155 cell needs `max_memory_bytes` well
     above the prediction to run at all.

5. **Major: the acceptance criterion is not sound as written.**
   - (i) **Safety on one shape only.** It checks safety at the audit shape. A width-aware share
     tuned there can under-predict at width 55, at 20k, or at narrow-width high F. *Fix:*
     `predicted >= measured` on every row, the 92 archived rows and all new rows, at j 2 and 4.
     Keep the documented lowest parallel ratio (1.29) unless the review justifies a change.
   - (ii) **The upper bound is undefined and inconsistent.** The plan quotes "1.35 to 1.75"; the
     IPSI rows in `coldterm.out` read 1.35 to 1.78, and the family-wide range is 1.29 to 1.94.
     *Fix:* make the upper bound a reported target, for example <= 1.94 against the same metric.
     Name the comparator: the RSS-adjusted footprint as in the calibration, or PSS rise over the
     pre-fit baseline. Check safety against both.
   - (iii) **"Serial predictions unchanged" rules out a fix route.** It forbids the draw fix that
     reading 3(a) may require. *Fix:* allow it, with the X106 draw-fit acceptance, which is at
     least 1.35 times the traced peak on every fitted cell.
   - (iv) **No loosened constants.** State that `MARGIN`, `FACTOR`, `MAX_JOBS`, `WORKER_BYTES`
     and `HELPER_BYTES` do not move. Add a deliberate-mutation test: a share that ignores width,
     or uses the narrow-width w at width 155, must fail a wide-width witness.

6. **Major: do not extend `FITTED["ipsi"]` from worker rows.** FITTED comes from the draw
   calibration (`extbox.py`). Widening it to 155 on worker-share rows would declare an
   uncalibrated draw in range. Censoring stays outside (0, 0) whatever happens.
   *Fix:* extend FITTED only with new draw cells that pass the draw fit. Otherwise accept that the
   audit shape is still reported as an extrapolation. That is honest, and the finding only asks
   that the prediction admit the fit within the margin.

7. **Minor: the regeneration chain is understated.** `generate.py` only copies
   `worker-share.json`. The fit lives in the archived `coldterm.py` (plans `b0e199f`). A
   width-aware share changes:
   - the `WORKER_SHARE` schema, `share()`'s signature, and its docstring;
   - `generate.workers()`;
   - the docs' (F, w, m) table and the "92 parallel runs ... 1.29 to 1.94" sentence, which is
     parsed from `rev9/coldterm.out`;
   - the hand pin `SHARES[("ipsi", 30)] = (1.39, ...)` in `tests/unit/test_longitudinal_memory_guard.py`.

   Above 20 folds, `share()`'s floor at the max-over-points makes the corrected 10-fold point
   move every F > 20 too. *Fix:*
   - Put the new `coldterm` script and records in plans, then copy them byte for byte into
     `tests/diagnostics/x106_j2d_memory/`.
   - Regenerate the literals ("do not edit by hand") and update the pin.
   - Run `python -m tests.docs_impact` and `nox -s docs`.
   - No study moves; no provenance entry is needed.

8. **Minor.** Say that the figures were rechecked at current main (they match), and coordinate
   the hot-file edit with X163 and any X168 pooled follow-ups that touch `predict()`.
