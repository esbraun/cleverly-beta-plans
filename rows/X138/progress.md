# X138 progress

## Current state

- **Now (2027-01-02):** attempt 4 is complete and the sealed gate has been opened, once. Three of six pairs are priced;
  both forests and lasso regression ship unpriced ([result](calibration-result.md)). Two pieces are free to start: the
  library change (`brief-costs.md`), and an amended plan for the three that missed, with new sealed designs.
  The lines below describe the state before the run.
- **Now (2027-01-01):** #1098 is on cleverly-tmle main with `COSTS` empty. Eric moved studies from the
  laptop to Google and approved the usage. The plan is rev 7.3: attempt 4 runs on one on-demand Google VM with
  whole cores (`plan-a1-rev7.md` section 12, brief `brief-calibrate-google.md`, launcher flag `--timing`),
  pinned to cleverly-tmle 45645f68. Since that pin, main changed only docstrings in `_fitting.py` and
  `_threads.py`, and nothing in the default library or the lock (checked at 30b94302). The independent
  review (`review-google-run.md`) found 6 majors in the launcher and the brief, now repaired (`launcher-repair.md`).
  The repair was read against each finding, its 13 launcher tests pass, and the brief's publish step was run on
  made-up records for an hourly, a complete, a stopped and a wrong-hash save: the first three publish without
  the sealed file, the last refuses. The sealed file stays out of git until `--final`; only its hash and size go in.
- **Why the new pin changes nothing in the design:** between d59c86c8 and 45645f68 the lock keeps
  scikit-learn 1.9.1, numpy, scipy and joblib. `library.py` now requests weights through metadata
  routing and builds the logistic lasso in `_sklearn_logistic.py`; `fit_learner` checks the routing
  before it fits. On five designs (500 to 5,000 rows, width 12 and 106) the default-library fits
  give the same prediction sums and lasso iteration counts at both commits, with CPU times alike up to the
  noise of a busy cloud VM (one forest fit 1.4x apart, its repeat 0.9x). On the new pin `hull` prints HULL OK, the dry crash-and-relaunch ends RUN COMPLETE, and
  `p03c_fit.py --smoke` round-trips its literals through main's `_cost.py`.
- **After the run:** `p03c_fit.py --records rows/X138/probes/p02c-records --queue
  rows/X138/probes/p02c-records/queue.json --out rows/X138/probes --tmle <tmle>/src` (after a STOP
  there is nothing to fit; put the sealed file beside a private copy of the records first, as the brief's
  "Verify each save" section says). Commit `p03c-frozen.json` and `p03c-fit.txt`, then run the same with
  `--final` once. Then a new cleverly-tmle PR from main: `COSTS`, `UNPRICED`, the docstring naming
  the VM's CPU model, an implementation review of the merged cost code and that commit, the docs check, the
  learner-choice notebook, the witnesses (`brief-witnesses.md`).
- Not statistical: the row prices computing time and changes no estimate, interval, label or refusal,
  and its first plan review was on 2026-12-07, so [the early challenge](../../guide/early-challenge.md) does not apply.
- Scratch: the VM's own disk, its snapshots in the private bucket, and the runner's download folder.

## Earlier state (to 2026-12-13)

- State (history): p02b calibration finished 12-11 05:38Z (plans #1574, merged into `claude/x138-plan`).
  p03b `--final` (one-thread forms; laptop arm not passed) FAILS the declared holdout gate for
  5 of 6 (member, task): only forest regression is within 1.5x on every holdout and engine
  design. Output: `probes/p03b-results.txt`, `probes/p03b-results.json`. Pattern: boosting
  and lasso under-predicted at 60k-90k (0.28x-0.66x), over-predicted on the small binary and
  coded holdouts (1.6x-2.7x); forest classification over by 1.26x-1.6x. Cause read from the
  records: the power-law-in-n terms cannot follow boosting's flat-then-linear cost (fixed
  per-iteration work over bins x width, then n x width), and lasso classification's p >= n
  cells (500-1k rows at width 355) are non-monotone convergence times that drag its fit
  (beta at its 1.5 bound).
- tmle `claude/x138-cost` d59c86c8 (PR #1098, CI green): also carries the X169-F1 serial-work
  hooks (`SerialWork`, `PlannedFits.serial_work`, `_cost_serial_work`). COSTS still the p03
  placeholder.
- Decisions: Eric chose "Re-plan the cost formulas" (card, 12-11 14:30Z). Eric chose "Run it
  on the laptop" (card cmsg_01SGEzGjUnRawkmyRzYxJfL95BBBYQedfkWU6rCaTmpq7Q, 12-12 16:49Z):
  the reviewed rev 7.1 design runs on eudaimonia through the local queue; the cloud brief
  `brief-calibrate-f.md` is NOT used.
- Rev 7.2 (plan-a1-rev7.md section 12): native Windows run (no WSL/Docker), parent and workers
  pinned to one logical processor on each of 4 performance cores (first P-core skipped),
  other-CPU read over those cores, Windows boot id / CPU model / clock, `cpus` in the hardware
  record, LF record files (.gitattributes -text), `idle --minutes 15` pre-flight must PASS.
  Gates, bands, cells and seeds unchanged. Local brief `brief-calibrate-laptop.md`, results
  branch `claude/x138-calibrate-g`. Opus review 12 of rev 7.2 next, then the brief goes to the
  local queue via the coordinator.
- Rev 6.3 (`plan-a1-rev6.md`, section 7): p02c attempt 1 (runner on `claude/x138-calibrate-c`,
  archive in plans #1589, NOT merged, kept as the record) stopped at ~6.3 h on the 25% discard
  rule (6 of 8 windows). Diagnosis: closing sentinel sets read the state of the worker that ran
  the window, not the machine; a real 12-16% slow phase (windows 2-5) went unseen. Fix: the
  closing set runs in a fresh worker that then runs the next window; other-CPU accounting
  fixed; records carry clock/pid/worker_seq; `archive --attempt N`. No gate, band or SPREAD
  changed. Attempt 1 data not reused; its sealed.jsonl stays hashed and unopened
  (sha256 7518fa57...). Review 8 (Opus): ready (d0d8ec5d); projection room is thin (~17.9 h
  vs 18.22 h), disclosed in section 6.
- Attempt 2 ("Run X138 cost calibration D") stopped 12-12 00:39Z at ~3.5 h: the cloud VM
  rebooted and rev 6.3 resumed only on the same boot. Archive plans #1592 (NOT merged, record;
  sealed.sha256 68bec555...). Rev 6.4 (690ba164, plan section 8): a new boot is a crash
  restart, judged by sentinels against the launch reference, same hardware, <= 2 restarts.
  Opus review 9: ready after fixes (ecd24617). Attempt 3 requested 12-12 ~01:10Z, results to
  `claude/x138-calibrate-e`, ~14-18 h.
- p03c_fit.py written (bc073cc8; forest floor fix 10569a04), smoke-tested on synthetic records.
  Real run: `python rows/X138/probes/p03c_fit.py --records rows/X138/probes/p02c-attempt-3
  --queue rows/X138/probes/p02c-records/queue.json --out rows/X138/probes --tmle <tmle>/src`,
  commit p03c-frozen.json + p03c-fit.txt, then the same with `--final` once.
- tmle #1098: main merged (9d98f57e) and rev 6.3 forms + four-count shape in the library
  (26c5603b: form classes, NotPriced/UNPRICED, total suppressed when boosting unpriced,
  test_cost_forms.py; targeted tests pass). COSTS empty until p03c. CI runs of that push
  cancelled on purpose.
- Attempt 3 ("Run X138 cost calibration E") stopped at ~5.4 h: 3 of 9 windows discarded by
  short spells the 40 s sentinel sets caught but the grid did not (archive plans #1596, NOT
  merged, record; sealed sha256 bb332b70...). Fable 5.2 (allowed: 2+ failed approaches) drafted
  rev 7 (`plan-a1-rev7-draft.md`): a window's state is estimated from the grid's repeat cells
  and every measurement is divided by it; sets no longer discard. Review 10: majors resolved in
  rev 7.0 (bfc93a31, ce675292, e36911f4, brief 88cdeafd). Review 11 (cbea294d): slope check
  could not gate (regression dilution). Rev 7.1 (5794a066): slope check reported only, V1 +
  raw-also rule gate; section 7 hours corrected (stops at the projection at >= 1.20x pace);
  20 h inside the top-up cuts it and finalizes. Dry smokes T/T2 pass.
- Attempt 4 (laptop): after review 12, the local queue runs `brief-calibrate-laptop.md`;
  then p03c with `--records rows/X138/probes/p02c-attempt-4`.
- Next step: review 12; laptop run; p03c fit + --final, fill COSTS/UNPRICED/docstring (name the
  laptop as the calibration machine), Opus implementation review of 26c5603b + COSTS commit,
  docs_impact waivers in the PR body, re-execute learner-choice notebook, witnesses
  p04/p06/p08, results plans PR, merge #1098.
- Two facts from closed audit rows for part A. At R0 (100k x 100, point law)
  `PlannedFits.default_core_hours` is None for `TMLE`, C-TMLE and DR-TMLE, so the priced
  `CostWarning` cannot fire there; X153-F2 added a count-based warning instead. X179-F1's time
  statement stays inert until `learners/_cost.py` `COSTS` has entries.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; witnesses gathered (X163-F10, X157, X168, X146); p01 member costs measured; part A plan drafted.
- 2026-12-07: plan reviews 1 and 2 (approve with changes), rev 3; p02 probe and brief; implementation commits 8d5c0e30, c7b3db60.
- 2026-12-09: resumed by "Finish X138 part A"; p02 runner requested.
- 2026-12-09: Eric kept the default library. Warning, docs, review 1 and remediation; p02 run and p03 fit accepted; COSTS filled; p05 R1 statements; witnesses to a runner.
- 2026-12-09: review 2 remediated; p06 plan step; OpenMP cap; wall stated over the CPU range; deviations declared.
- 2026-12-09: review 3 (approve with changes) remediated; deviation texts corrected; p07 wall re-read (point passes); tmle #1098 opened.
- 2026-12-09: plan-a1 rev 5 and p02b probe; CI fixes for the cost preview on #1098; laptop thread arm done.
- 12-09 18:20Z: p03b_fit.py written (plan-a1 rev 5 items 4, 6, 7 and review-4 rules; holdouts/engine only under --final). Smoke on the partial grid (classification core, 70 cells per member): (A) chosen for all three; lasso classifier LOCO RMSE 0.84 (beta at its 1.5 bound), watch on the full grid. Thread, laptop-agreement and factor paths exercised on substitute data; literals round-trip through _cost.
- 12-11 05:45Z: p02b finished (#1574); p03b --final fails the holdout gate for 5 of 6 (member, task); card to Eric.
- 2026-12-11 07:10Z: rev 6.2 plan through reviews 5-7; p02c harness and brief committed (5f8ef1d); runner held for Eric's card.
- 2026-12-11: Eric picked the re-plan; p02c attempt 1 stopped (discards); rev 6.3 fix (c34efa06), review 8 ready (d0d8ec5d); attempt 2 requested.
- 2026-12-11 22:00Z: p03c_fit.py (bc073cc8, 10569a04); library forms on #1098 (26c5603b); attempt 2 running.
- 2026-12-12: attempt 2 stopped on a VM reboot; rev 6.4 (reboot-tolerant), review 9; attempt 3 requested.
- 2026-12-12: attempt 3 stopped (spells); Fable rev 7 draft, reviews 10 and 11, rev 7.1 (5794a066); card to Eric on how to finish.
- 2026-12-12 16:49Z: Eric chose the laptop run; rev 7.2 (Windows, core pinning, idle pre-flight) and local brief written.
- 2026-12-13 23:00Z: laptop run not started; local queue order L-D3R, L-A2R, L-A1, then X138 (coordinator asks Eric to disable Windows Automatic Maintenance before launch). #1098 conflicts with main: merge main only with the COSTS commit. Remaining after the run: p03c fit + --final, COSTS, implementation review, notebook, witnesses, merge #1098.
- 2026-12-13 23:01Z: Eric: 0.2.11 deploys once the active cloud runners finish, without the laptop calibration. X163-F10 ships OPEN in 0.2.11 (main has no cost statement; #1098 stays unmerged, COSTS empty). The laptop run is pulled from the pre-release local queue. RESUME AFTER 0.2.11 (only with Eric's OK; all work stops at release): start the local brief `rows/X138/brief-calibrate-laptop.md` (plans head of this branch, tmle pin d59c86c8, results `claude/x138-calibrate-g`), then the "Next step" list above. #1098 then needs main merged in with the COSTS commit (conflicted since 12-12). Target release: 0.2.12.
- 2026-12-13 23:40Z: Eric merged the attempt 1-3 archives (plans #1589, #1592, #1596) into `claude/x138-plan` as records; their data is still never used for prices and no sealed.jsonl is opened. Main merged into tmle #1098 (a77530e9, memory-guard conflict in longitudinal/estimator.py resolved; cost and memory-guard tests pass) and into this branch at Eric's request; neither PR is merged (X138 paused).
- 2026-12-13 23:49Z: Eric merged cleverly-tmle #1098 (merge 909efea7) and plans #1481 (c344158d). Main now carries `CostWarning`, the rev 6.3 forms, NotPriced/UNPRICED and the X169-F1 serial-work hooks, with `COSTS` EMPTY: the warning never fires, so X163-F10 stays OPEN in 0.2.11. Branches `claude/x138-cost` and `claude/x138-plan` are deleted on merge. RESUME (after 0.2.11, with Eric's OK): pin the laptop brief to current tmle main instead of d59c86c8 (re-check that `fit_learner` timing paths are unchanged), run `brief-calibrate-laptop.md`, then p03c fit + `--final`; open a NEW tmle PR from a fresh branch off main with the COSTS/UNPRICED/docstring commit, Opus implementation review of the merged cost code + that commit, docs_impact waivers, learner-choice notebook re-execution, witnesses p04/p06/p08 (`brief-witnesses.md`), results plans PR. Target 0.2.12.
- 2026-12-27: row claimed again; laptop brief re-pinned to 45645f68 after the checks above; queue/87.md added.
- 2026-12-27: fresh review of the re-pinned brief: 1 blocker (the lean clone leaves out the designs and records), 4 majors (settings not all restored, twice; harness refusals read as crashes; a stale queue entry), 5 minors. All fixed.
- 2026-12-27: repeat review of the brief: no blocker, 3 majors (script policy, saved settings overwritten, a branch check that always fails) and 3 minors, all fixed as the reviewer proposed. The laptop is in use, so the run is on hold.
- 2027-01-01: moved from the laptop to Google on Eric's word; plan rev 7.3, new brief, launcher flag `--timing`; the laptop and old cloud briefs and queue/87 deleted.
- 2027-01-01: independent review of the Google run: 6 majors, 3 minors; repaired, read and merged.
- 2027-01-02: cleverly-tmle #1429 opened (prices for boosting and logistic lasso). Programs for the second run reviewed and repaired (`review-harness.md`); cost forms wait on tmle branch `codex/x138-forms` for the PR that adds new prices.
- 2027-01-02: CI on cleverly-tmle #1429 found that the cost check broke fits of a vector treatment with a continuous part; fixed on the branch. It merges after #1431 and needs `learner-choice.ipynb` run again. The second timing run starts without waiting for it.
