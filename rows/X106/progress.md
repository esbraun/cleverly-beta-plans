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
- 2026-11-15: part K6 (this thread): comparison plan rev 2.1, design review (K6a READY, K6b withdrawn), implementation review (merge), acceptance review (REVISE on the band digest, fixed): the default Mammen band fill is 1.75x faster and the 100k conditional fit 1.84x, bitwise (`K6/acceptance.md`). Wave 2 threads C2, J1, K1, K4/K7/K8, L opened 11-14 23:58Z; G waits on Fix-15, X101, X104.
- 2026-11-15 01:xxZ: part C2 (thread "Design bounded-memory continuous survival"): design note and comparison plan rev 2.1 in `rows/X106/C2/` (subject-chunked walk replaying per-unit state from the walk's history, bitwise with main for risk targets; event-support grid; threads as a second PR). Design review 1 REVISE (2 blockers, 9 majors, all adopted), re-review of rev 2: C2a READY, C2b READY, C2c REVISE (R2 adopted in rev 2.1). Implementation goes to an Opus-medium continuation thread.
- 2026-11-15 00:55: part I implemented and reviewed (cleverly-tmle `claude/project-thread-ld3koj` @ e75413af; implementation review "merge" after remediation); halted for usage before the section 7 measurements and the PR. See `rows/X106/I/handoff.md`.
- 2026-11-15 00:50Z: PAUSED on Eric's usage stop. State for restart (thread "Implement plans PR 646 next"):
  part A done (#684, #685); part B done (#682); C1 done (#687, follow-up #688 by the C1 thread).
  K6: code PR cleverly-tmle #692 merged by Eric at 00:47Z before CI finished; on restart, check
  main CI for anything K6 turned red, then rerun the public 100k cell once on
  main (`K6/evidence/2026-11-15/drive.py pub 100000 3 postmerge`, with the cand arm pointed at a
  main worktree, as part A's `drive_main.py`) and record it in `K6/acceptance.md`. Wave 2 threads
  (own state in their threads and lines): C2 design cmsg_01SGEzGjUnRawkmyRzYxJfL9UBJw7gA1WRiA2ekVvbj3wr,
  J1 cmsg_01SGEzGjUnRawkmyRzYxJfL9GF25WBhFmF9qPKfdkCwEQm, K1 cmsg_01SGEzGjUnRawkmyRzYxJfL93F5j191rPk3HL4AGbUG64F,
  K4/K7/K8 cmsg_01SGEzGjUnRawkmyRzYxJfL9LB6w8XKXdHKq9UMDmZv9b3 (plans #667; K4 now owns the
  training-support preflight counts, K1 told to exclude them; K7b waits on part I), L
  cmsg_01SGEzGjUnRawkmyRzYxJfL97YHyGx1hjCTeEoxpRQptSD. E, F, I: see their threads. G waits on
  Fix-15, X101, X104; wave 3 (D, H, J2, J3, K2, K3, K5) waits on Fix-9, X70 (b2), X54 A/B, P1.
  Routed to the coordinator: CoxHazard step-halving accepts a +inf trial likelihood (cox.py ~212),
  needs a fix row. Main CI red at 132849b6 from X54 part e (#681), not X106.
- 2026-11-15: parts K4, K7, K8 (thread "Profile AdaptiveIPTW, importance and Cox at scale"), comparison plans and design reviews in `rows/X106/K4/`, `K7/`, `K8/`:
  - K4 rev 2.1, READY after two reviews. Profiling found the plan row's invariant cache below the practical threshold (at most about 0.25 s of 6.18 s for `AdaptiveIPTW` at 1m), so it is assessed and not taken. K4 instead owns the training-support preflight unit counts in `_check_training_support` (0.72 s of the 1.06 s preflight at 1m; shared by every TMLE-family fit). Part K1 excludes those counts. The `missing_training_support` rewrite was dropped (slower on many-valued supports).
  - K7 rev 2.1: K7a (`variable_importance(keep_fits=...)`, facts kept without the fits) READY. K7b (planned-fit count) is deferred until part I merges and gets its own design review; K7 stays open until then. Requirement for X104: a refutation or sensitivity consumer of a `keep_fits=False` result must refuse with `API_REDIRECTION` (the `fits` property already does).
  - K8 rev 3: K8a (log likelihood alone in the Cox step-halving trials) and K8b (information in column blocks, 32 MiB), both READY after three reviews. Both bitwise. A baseline defect found in review (an accepted `+inf` halving trial) goes to the X106 thread for routing to a fix row.
- 2026-11-15 00:5xZ: K4/K7/K8 paused for usage (coordinator stop). State: code on cleverly-tmle branches `claude/x106-part-k8` (`ea6aaa2e`; K8a commit `2f919cff`), `claude/x106-part-k4` (`9d563739`), `claude/x106-part-k7` (`76da5ac3`), all from main `b2cc2573`, no PRs yet. K4 implementation review READY (`K4/implementation-review.md`, both findings fixed). K7 and K8 implementation reviews were stopped unfinished; rerun both. Harness (`child.py`, `drive.py`, `stats.py`, `pilot.sh`) and the partial pilot (K8 p = 20 interaction, base vs K8 and base vs K8a, isolation true, digests equal) are in `K8/evidence/2026-11-15/`; arms are worktrees `/tmp/claude-0/wtk/{base,k8a,k8,k4,k7}` (recreate with `git worktree add --detach`). Next: rerun `pilot.sh`, size n per plan 2.2, run acceptance cells per each plan, write `acceptance.md` per part, rerun K7/K8 implementation reviews, then one cleverly-tmle PR per part, admin-merge on green, post-merge check, tell the C1 thread the post-K8 Cox peak model. K7b waits for part I. X104 and X106 threads were told about the `keep_fits=False` refusal, K1 excluding the preflight counts, and the Cox `+inf` defect.
