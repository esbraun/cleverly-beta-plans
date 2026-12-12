# X138 progress

## Current state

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
- Decisions: Eric chose "Re-plan the cost formulas" (card, 12-11 14:30Z). No open decisions.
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
- Next step: after attempt 2, p03c fit + --final, fill COSTS/UNPRICED/docstring, Opus
  implementation review of 26c5603b + COSTS commit, docs_impact waivers in the PR body,
  re-execute learner-choice notebook, witnesses p04/p06/p08, results plans PR, merge #1098.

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
