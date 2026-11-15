# X106 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14: part B (thread "Batch targeting curves to cut memory"): comparison plan rev 1, design review (B1 REVISE, B2 REVISE, 16 findings), rev 2 adopts every finding; implementation next.
- 2026-11-14: plan rev 1, review 1 (amend), rev 2, review 2 (amend), rev 3 final.
- 2026-11-14 20:xx: part F comparison plan rev 2 after design review (amend then implement; every finding adopted); F4d closed at stage 0.
- 2026-11-14 20:4x: part E comparison plan rev 2.1 (`rows/X106/E/`); design review: E1 READY after two rounds (all findings adopted), E2 gate READY. E1 implemented on cleverly-tmle `claude/project-thread-r8p41x` (bitwise; study spot replay bitwise). Next: pilots and acceptance runs.
- 2026-11-14: C1 comparison plan rev 2.1 and design review (rev 1 REVISE, rev 2 READY) in rows/X106/C1/.
- 2026-11-14: part I (fit-budget preview, now `planned_fits`): comparison plan rev 5 in
  `rows/X106/I/`, after three Opus-medium design reviews (REVISE, REVISE, REVISE then READY at rev
  5); implementation starts on cleverly-tmle `claude/project-thread-ld3koj`, PR after release #673.
- 2026-11-14: C1 implemented (cleverly-tmle claude/project-thread-acmynv e2640ec8; implementation review merge-after-fixes, all fixed); acceptance packet READY (rows/X106/C1/acceptance.md). PR waits for release #673.
- 2026-11-14: part B: implemented (cleverly-tmle branch `claude/project-thread-a6443y`), implementation review READY after fixes, comparisons done (`B/acceptance.md`: B1 and B2 READY; 100k peak 12x lower, 1m feasible at 1.7 GiB); PR opens after release #673.
- 2026-11-14: part A comparison plan rev 2.3, design reviews 1-2, implementation review, acceptance review; A1/A2/A3a READY, A4 READY after rev 2.3 (own PR).
- 2026-11-14: part B merged as cleverly-tmle #682; P100 rerun once on main e973c0a7 is byte-identical to the acceptance runs at a 370 MiB peak (`B/acceptance.md`). Part B done.
- 2026-11-14 21:47Z: part A merged as cleverly-tmle #684 (A1, A2, A3a, X106 roadmap item) and #685 (A4); post-merge check on main bitwise, timings match acceptance (`A/acceptance.md`). Part A done.
- 2026-11-14 22:xxZ: part F merged as cleverly-tmle #686 (overlap without the support report, 1.6x to 5.1x; influence Kish read once, 1.5x to 2.4x; balance one-pass ranking 4.2x at P = 5,000; display limits `max_points`, `max_rug_points`, `max_intervals`, `page`; every default figure byte-identical). Follow-up #689 restores the influence peak memory at 1m and closes impl-review m1. Acceptance `F/acceptance.md` (all components READY or closed; F4b closed post-A at 0.36 s), acceptance review `F/acceptance-review.md` answered.
- 2026-11-14 23:2x: part E acceptance complete: every cell passes (fit 4.6x to 5.2x faster at 100k, 4.8x at 300k, 5.1x at 1m, 2.0x at 10k; bitwise outputs; fit memory about 18% lower); E2 not pursued; implementation review READY. Packet `rows/X106/E/acceptance.md`.
- 2026-11-14 23:5xZ: part E merged as cleverly-tmle #691 (main b2cc2573). Post-merge check on main: cell A 100k, output hash equals all 14 acceptance runs, fit 10.4 s against the acceptance candidate mean 11.6 s and baseline 55.1 s (`E/evidence/2026-11-14/results/postmerge-A-100k.jsonl`). Part E done.
- 2026-11-14 23:55Z: cleverly-tmle #689 merged (911d6b78); post-merge public calls on main b2cc2573 byte-identical to base, timings as accepted. Part F done.
- 2026-11-15: parts K4, K7, K8 (thread "Profile AdaptiveIPTW, importance and Cox at scale"), comparison plans and design reviews in `rows/X106/K4/`, `K7/`, `K8/`:
  - K4 rev 2.1, READY after two reviews. Profiling found the plan row's invariant cache below the practical threshold (at most about 0.25 s of 6.18 s for `AdaptiveIPTW` at 1m), so it is assessed and not taken. K4 instead owns the training-support preflight unit counts in `_check_training_support` (0.72 s of the 1.06 s preflight at 1m; shared by every TMLE-family fit). Part K1 excludes those counts. The `missing_training_support` rewrite was dropped (slower on many-valued supports).
  - K7 rev 2.1: K7a (`variable_importance(keep_fits=...)`, facts kept without the fits) READY. K7b (planned-fit count) is deferred until part I merges and gets its own design review; K7 stays open until then. Requirement for X104: a refutation or sensitivity consumer of a `keep_fits=False` result must refuse with `API_REDIRECTION` (the `fits` property already does).
  - K8 rev 3: K8a (log likelihood alone in the Cox step-halving trials) and K8b (information in column blocks, 32 MiB), both READY after three reviews. Both bitwise. A baseline defect found in review (an accepted `+inf` halving trial) goes to the X106 thread for routing to a fix row.
