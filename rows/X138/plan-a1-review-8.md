# X138 plan A1, review 8 (rev 6.3 changes only)

Reviewer: Opus, medium. Scope: plan section 7, the 3.1 Processes bullet, 3.4 "Attempt 1's
speed", section 6, and `git diff 5b03aef c34efa06` of `p02c_calibrate.py` and the brief.
`sealed.jsonl` was not opened anywhere. A dry smoke ran in `/tmp` (since deleted): a crash after
15 fits with restart and resume, and a run with slow injected sets 2 and 3.

**Verdict: ready.** Two disclosure additions to section 6 were applied with this review. No
code change.

## Findings

1. **Fresh-worker closing set (pass).** `close_window` reads the old worker's CPU delta, then
   `new_worker()` (kill, spawn, warm-up), then the set. `drive` opens the next window in that
   worker (`if self.worker is None` only after a fresh process). The smoke confirms that each
   window's fits carry the pid of the set that opened it, and that the burn-in and settling
   worker runs the first window. The discard rule is unchanged: slow sets 2 and 3 discarded
   windows 1-3 (window 3 by its failing opener) and window 4 passed. A machine slowdown that lasts
   to a set boundary fails the 1.10 median band at 12-16%. Two gaps remain, both disclosed now in
   section 6: a burst that starts and ends inside a window (as before), and a phase that small
   sentinel fits do not feel even in a fresh worker. The second is visible only to the
   non-gating window-effect diagnostic. Over-discarding: attempt 1's first sets in fresh burn-in
   workers read 0.94-1.03, well inside the bands.
2. **Other-process CPU (pass).** busy delta − old-worker delta − the new worker's whole CPU
   (spawn, warm-up, set; it starts inside the span) − parent delta. No double count. The next
   window's `w0` includes the warm-up and set, so it is not subtracted twice. Smoke readings were
   1.5-4.7% on a dry queue.
3. **Lifecycle bookkeeping (pass).** A crash inside the new close (spawn or set) leaves the window
   open, and restart marks it `crash`. The window counter, requeue, the discard check, projection
   and trims, and `check_hard` are untouched. `worker_seq` restarts at 1 per session, so it is
   unique only together with `session`. Records carry both, which is fine for diagnosis.
4. **Gates (pass).** `REAL_CONFIG` and every band, threshold, limit and `SPREAD` are unchanged.
   Not reusing attempt 1 is right: different session, in-worker sets.
5. **Projection room (disclosed, not blocking).** Projection ≈ B + 3.04 × block-1 wall,
   requeued fits included. At 1.20x it is 17.9 h against 18.22 h after trims. So one discarded
   block-1 window or a burn-in past ~1.3 h stops the attempt. 3.4's "under the limit without a
   trim" holds only with neither. Added to section 6. The rule is not changed.
6. **Brief (pass).** Branch `-d` throughout, `archive --attempt 2` (the harness refuses an
   existing folder), foreground polling, hourly pushed checkpoints, and the relaunch and stop
   table are all mechanical.
