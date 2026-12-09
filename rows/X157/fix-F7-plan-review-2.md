# Review 2 of the X157-F7 fix plan (rev 2)

**Verdict: approve with changes.** Rev 2 takes review 1's findings: the budget arithmetic, the respawn defect, the
five causes, the confounding-free ladder, the safety rule on every row, the fixed constants, FITTED, and the
regeneration chain. Two issues still block a mechanical brief. The respawn correction is unsound as specified
(finding 1), and the comparator and the attribution rule are left open (findings 2 and 3). The rest are edits.
I rechecked at cleverly-tmle `530661c9`, today's main. `predict()` still gives 2.00 / 10.21 / 16.41 GiB at
j 1 / 2 / 4 at the audit counts, and 18.68 GB at F 20, j 4, width 155, 100k.

1. **Blocker: the respawn correction is undefined where it matters, can understate, and is not the guard's
   convention.**
   - Undefined. In `workers-f10-100k`, IPSI and SDR at F 10, j 4 have `new_workers` 4 of 4. No worker
     survives, so there is no "median idle of the others" to subtract.
   - Can understate. The archive cannot be corrected per pid either: `workers.py` records neither per-pid
     idle RSS nor which pid gave `worker_max`. Review 1's "about 1.06" came from subtracting the 240 MiB
     constant, not from the stated rule.
   - Understates by design. Idle RSS after a fit is far above `WORKER_BYTES`. The cold IPSI and SDR rows at
     100k F 10 read 716 to 963 MiB idle, and 287 to 378 at 20k. Subtracting a survivor's idle from a
     respawned worker therefore removes working memory, not just the import baseline.
   - Removes a real cost. The respawns are loky's leak check: `_MAX_MEMORY_LEAK_SIZE = 3e8` in
     `loky/process_executor.py` restarts a worker that has grown 300 MB between tasks. That happens at
     100k, F > j. It is a real cost of a user's call: a new import baseline, and possibly old and new
     processes alive together. The guard must cover it, not have it corrected away.

   *Fix:* measure cold, one fresh process per cell, as `coldworkers.py` does with BLAS threads at 1. Take the
   children's whole RSS (and PSS) at the peak instant, less `j * WORKER_BYTES + HELPER_BYTES`. That is the
   guard's own convention. Record the pids seen over the fit and `children_at_peak`, and flag any row with
   more than j + 2 processes at the peak. Drop the warm rows from the (F, w, m) fit: the cold rows already
   cover IPSI and SDR at F 10 at 100k, j 2 and 4. If a warm row must be kept, correct it by at most
   `WORKER_BYTES` and only when `new_workers` equals the worker count. Never subtract more than the guard adds
   back. Rename the `respawned` flag to a respawn count.
2. **Major: the sharpness comparator is still unnamed.** "On the same metric" leaves the choice open, and
   choosing RSS makes the ≤ 1.94 target easier than PSS. Safety against both is redundant, because PSS ≤ RSS.
   The finding's symptom is in PSS (6.47 GB whole tree; 5.93 GB above the data).
   *Fix:* state the following.
   - Safety is checked on the RSS-adjusted footprint (`max(parent part, parent traced) + children part`).
   - Sharpness is reported on both metrics; the ≤ 1.94 target applies to the RSS-adjusted footprint.
   - The measured value is the maximum over repeats.
   - The finding's end-to-end outcome is reported: whether the audit call is admitted under
     `max_memory_bytes=15e9`.
   - PSS sampled at ≥ 100 ms can miss a short peak and so flatter the PSS ratio. On the audit cell, also
     run once with PSS at 20 ms and report the gap.
3. **Major: there is no rule that apportions the excess among the five causes.** Without one, rev 3's
   choice of route is post hoc. *Fix:* fix the table now, one row per cell. Then define each cause's share
   of the excess at the audit cell, in bytes, as the drop in `predict()` when only that input is replaced
   by its measured value:
   (3) `draw_bytes` to the traced draw; (1) the 10-fold w to the cold rows' w; (2) the narrow w to the
   width-155 w; (5) w and m to the same-j values; (4) the RSS-adjusted footprint less the PSS rise.

   Columns: `draw_bytes` / traced draw; w and m against the traced draw and against `draw_bytes`;
   `predict()` / RSS-adjusted; `predict()` / PSS rise; the respawn count.

   A route is taken only for a cause whose share is at least, say, 10% of the excess.
4. **Major: safety must be end to end, and a draw repair is checked beyond the fitted cells.** The 1.29 to
   1.94 figures (`coldterm.py`) use the *traced* draw, while `predict()` uses `draw_bytes`. A fix that
   passes coldterm's ratio can still under-predict once the draw is lowered (route 3). Also, "at least 1.35
   times on every fitted cell" covers no wide or censored shape at all.
   *Fix:* require `predict()` ≥ measured on every archived row, with counts built from `cases.py`, and on
   every new row. Require every row to read ≥ 1.29 after the fix, not only the row that read 1.29 before;
   any exception goes to review. A draw repair also has to keep every new j 1 cell, `extbox.out`'s checked
   extensions and the serial audit reading (1.75 GB whole process) above the traced or measured peak.
5. **Major: the scope rule conflicts with two routes and with a possible result.**
   - Route 5 (w and m per j) changes `WORKER_SHARE`'s schema for every family, which contradicts "other
     families keep their literals".
   - Cause 2 assumes that w falls with width. If the ladder shows it *rises*, then SDR and the 11
     width-blind families (all measured at T 8, R 2, narrow) are suspect at wide shapes.

   *Fix:* say that any change to the formula or the schema re-runs the end-to-end check over all 92 rows.
   If w rises with width, file a finding for every other family rather than leaving them silent.
6. **Major: the design cannot separate draw from share on the one-factor checks, and it has no drift
   anchor.**
   - The uncensored and 2-tilt checks run at j 4 only, so they have no j 1 traced draw. Add j 1 to each
     (+2 runs).
   - The library and the box have changed since the 19 November calibration. Rerun one archived IPSI cold
     cell (T 8, R 2, P 2, F 10, 100k, j 1, 2 and 4) to check that it reproduces `coldworkers.jsonl`
     within 5%. Without that, the 92 archived rows are not comparable to the new ones.
7. **Minor: the brief needs exact cell parameters and run mechanics.** State the P values that give widths
   about 20, 55 and 155 at T 5, 3 tilts, censored (and check the resolved `counts.width`); whether repeats
   apply to j 1 cells; the cleverly-tmle commit and library versions stamped in every record; resume on
   restart, as `coldworkers.py` does; run order (anchor, audit cell, F 10 cells first, so a short session
   still decides causes 1 and 3); a watchdog that aborts a cell, recording `oom`, below 1 GB available; and
   `max_memory_bytes` 20e9 for the F 20, j 4, width 155, 100k cell (predicted 18.7 GB). My count is 45
   ladder + 36 repeat + 8 one-factor + 3 audit + 9 SDR + 3 anchor runs, about 104. The archived 100k F 10
   narrow runs took 30 to 37 s and the audit ran in 108 s, so 4 to 6 h holds.
8. **Minor: the mutation test is tied to a route that may not be taken.** *Fix:* rev 3 names one
   deliberate-mutation control per route chosen (cause 1: w = 1.39 restored; cause 3: the un-repaired draw;
   each must fail an audit-cell witness), pinned from records copied into `tests/diagnostics/x106_j2d_memory/`.
9. **Minor: the hot-file status is stale.** Since the plan, `d5efb460` and `e5b33c35` (X137 pooled refit)
   changed `_memory_guard.py` and `generate.py` on main; the IPSI figures are unchanged (node-wise fit).
   *Fix:* rebase on `530661c9`, note `generate.py` in the chain, add X137 and X168 to the coordination note.
