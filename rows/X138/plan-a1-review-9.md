# X138 plan A1, review 9: revision 6.4 (resume across a VM reboot)

Scope: `git diff 4eee14c9 690ba164` only (plan section 8 and its edits to 3.1, 3.4-3.6, 6; the
harness `probes/p02c_calibrate.py`; the runner brief `brief-calibrate-c.md`). No `sealed.jsonl`
was opened. The calibration was not run; a dry smoke ran in `/tmp` and was deleted.

**Verdict: ready after fixes applied** (three small mechanical fixes, below, committed with this
review).

## 1. Meaning of the timing gate

- The header now defines "the calibration machine" as one attempt: one launch, one burn-in
  reference, one CPU model and core count. Every window on every boot is judged against that one
  reference by the unchanged set rule, so a reboot is held to exactly the standard drift on one
  boot is held to. The reference is never reset (the harness reads the first `reference`
  record and only the burn-in writes one). This keeps the gate's meaning.
- What the sentinels cannot see, the hardware, is checked (`nproc`, the `model name` strings).
  Residual, accepted: a new host of the same model inside the band (median 1.10, member 1.20) is
  a systematic step pooled into one attempt. It is far inside the 1.5x gate, and the boot effect
  of the post-run diagnostic reports it beside f in 3.6. On a CPU without `model name` lines
  (ARM) both sides read "unknown" and the model check is vacuous; the calibration VM is x86.
- The replication (3.6) still compares one other session against one attempt; reporting the
  within-attempt boot effect beside f is the right reading. The stopped-attempt rule (3.4) now
  rests on "different burn-in references", which is the true reason and consistent with 3.1.
- No "same-session" wording remains in the gate statement; 7's docstring item adds the boot
  count. Consistent.

## 2. Harness logic

Correct as written:
- Boot detection compares with the boot of the last session (`restart` lines now carry
  `boot_id`), so the second restart is judged against the first restart's boot. `boot_seq` counts
  new boots. Restart count `n > max_restarts` stops on the third, of either kind.
- Gap is from the newest record-file mtime, computed before the restart line is written; limit
  2 h same boot, 6 h new boot. Hardware is checked before the crash close.
- Crash discard: the open window is closed `crash` and replay requeues its fits; crash windows
  stay out of the 25% count (unchanged).
- Projection: `settle_span` records (start/end on the run clock) inside block 1 are subtracted
  from the scaled wall and counted once in the run-clock term; a restart between block 1's end and
  the projection is handled the same way. A session that dies mid-settle writes no span, so its
  partial settling stays in the scaled wall (conservative; acceptable).
- Records: grid and sealed lines carry `session` and `boot_seq`; sentinel lines too. `worker_seq`
  restarts at 0 per session, so (`session`, `worker_seq`) identifies a worker.
- Test hooks: `Run.__init__` refuses a real queue with either `P02C_TEST_*` variable set, before
  any write (verified against the committed queue: nothing was created). `--inject` likewise.
- The rev 6.4 keys come from the harness when the committed `queue.json` lacks them (it does) and
  the launch line records them.

Fixed here:
- **F1, downtime leak into the run clock.** `clock0` is the last stamped sentinel's clock plus
  (newest file mtime - its `t_unix`). A restart writes its `restart` ledger line before any
  sentinel; if that session died before its first sentinel record, the next restart carried the
  whole gap (up to 6 h) into the run clock, which can trip the 20 h stop. The restart now writes a
  `session_start` sentinel record (stamped) before any other write. Smoke: a restart killed after
  5 s followed by a 10-25 s gap resumed at the dead session's clock, gap excluded.
- **F2, short settling after a new-boot restart died mid-settle.** The next restart on that boot
  is "same boot" and settled only 40 min, defeating the 60 min new-boot minimum (D2's slow first
  hour). A restart now uses the long settling when its boot is not the launch's and no settling
  has completed on it (`settle_span` with that `boot_seq`); `settle_compare` records
  `long_settle`. Plan section 8 changes 3 and 6 say so.
- **F3 (brief).** A reboot may empty `/tmp`: the pid file, log and `wait_run.py` can vanish. The
  relaunch paragraph now says to treat a missing pid file or log as a crash, refetch
  `wait_run.py`, and report a lost pre-reboot log (the ledger keeps the restarts).

Dry smoke (after the fixes): crash after 4 fits; new-boot restart killed at 5 s; same-boot
restart on that boot settled long, compared, resumed, projected and completed; `status` reports
2 restarts, 2 boots, 1 crash window. Records carried the expected `session`/`boot_seq` pairs.

## 3. Nothing else changed

Bands, thresholds, `SPREAD`, seeds, gates, the projection limit, trims and the 20 h stop are
unchanged; `queue.json` and `heavy.json` are not in the diff. `REAL_CONFIG` gains only the three
reboot keys, which a regenerated queue would carry but the committed one does not need.

## 4. Brief

Mechanical for a Sonnet runner: attempt 3 on `claude/x138-calibrate-e`, fresh `$OUT` check, the
hook variables unset, `model name` reported, immediate unchanged relaunch after any end that is
neither `RUN COMPLETE`, `STOP:` nor a traceback, the harness deciding whether to resume,
foreground 50-minute polls with hourly pushed checkpoints, `--attempt 3` on archive, and no use
of calibrate-c/-d. With F3 it also survives a wiped `/tmp`.

Budget arithmetic checks: 1.0 + 14.08 x 0.86 = 13.1 h; 20 h run clock + 2 x 6 h gaps = 32 h wall.
