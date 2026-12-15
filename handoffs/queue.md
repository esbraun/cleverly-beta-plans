# Handoff: local queue (eudaimonia, the "Run the local Study queue" thread)

- Written: 2026-12-13 23:10 UTC by the local queue thread (Remote Control session on eudaimonia)
- Thread: Run the local Study queue (cmsg_01SGEzGjUnRawkmyRzYxJfL9J2kHzxcfrNJ1nvC4ZRmWom)
- Reason for the restart: other. Eric paused all work except the active cloud runners and the
  0.2.11 release (2026-12-13 23:02 UTC, messages cmsg_01SGEzGjUnRawkmyRzYxJfL98SFKo23z7PoS4GqViy3P6y
  and cmsg_01SGEzGjUnRawkmyRzYxJfL9W9sKEhaRQk1zCjJmHsNNUx).

## State

The X151 local queue (`~/x151-regen/queue2.sh`) was stopped at 23:02 UTC while runner L-D3R's first
row, `two_phase_tmle-r10`, was running. It had run for about 13 h, and its R reference (1,200
shift draws) and Python primary fits were finished. The Python property loop was part-done. Its
run scratch is kept, so a relaunch at the same commit and Python resumes it. Nothing else was
running. Docker is idle. Neither the X138 calibration nor the X141 selective resume has started.

## Branches and commits

Every result below is pushed. Each `claude/x151-regen-<slug>-<suffix>` branch in cleverly-tmle has
a log copy on the same-named plans branch under `rows/X151/fixes/regen/<key>/`.

| repo | branch | head | notes |
| --- | --- | --- | --- |
| cleverly-tmle | claude/x151-regen-drtmle_mar_multi_arm-r4 | 8a322d69 | L-D1R, exit 0, reported |
| cleverly-tmle | claude/x151-regen-adaptive_iptw-r4 | 8e93c9f3 | L-D2, exit 0, reported |
| cleverly-tmle | claude/x151-regen-drtmle_composite-r4 | f43cfab3 | L-D2, exit 0, reported |
| cleverly-tmle | claude/x151-regen-drtmle_oat_per_arm_strata_missing-r4 | 0cb3f411 | L-D2, exit 0, reported |
| cleverly-tmle | claude/x151-regen-drtmle-r4 | 2a0f63e3 | L-D2, exit 0, reported |
| cleverly-tmle | claude/x151-regen-drtmle_oat_per_arm-r4 | c370e163 | L-D2, exit 0, reported |
| cleverly-tmle | claude/x151-regen-multi_arm_drtmle-r4 | e6bf3d6b | L-D2, exit 0, 23.5 h, reported |
| cleverly-tmle | claude/x151-regen-tmle_mar_attributable-r4 | 495294de | L-D4, exit 0, reported |
| cleverly-tmle | claude/x151-regen-tmle_mar_arm_indexed_cvtmle-r4 | 7a943ac9 | L-D4, exit 1 on two interval_calibration gates; outputs committed; reported |
| cleverly-tmle | claude/x151-regen-ctmle_derivative-r4 | b0ac529c | L-D4, exit 0, reported |
| cleverly-tmle | claude/x151-regen-ctmle_sequences-r4 | 735ab865 | L-D4, exit 0, reported |
| cleverly-tmle | claude/x151-regen-two_phase_tmle-r10 | 4be7f710 (RUN) | L-D3R, paused mid-run, no results yet |

## Runs in progress or pending

All are paused. Resume them in this order, one at a time, through the queue scripts in
`~/x151-regen` (`row.sh`, `push.sh`, `ld3r.sh`, `queue2.sh`). Every row uses the
`windows_map_release.py` wrapper.

| order | runner | row | RUN | results branch | notes |
| --- | --- | --- | --- | --- | --- |
| 1 | L-D3R (rerun-10) | two_phase_tmle-r10 | 4be7f710 | claude/x151-regen-two_phase_tmle-r10 | resumes from `%LOCALAPPDATA%/cleverly/runs/two-phase-tmle/669fb54b8933` (2,400 primary and 3,246 property checkpoints). If its `_lock` blocks the relaunch, check that no python process is alive, then report it rather than removing it by hand |
| 2 | L-D3R (rerun-10) | ltmle_few_cluster-r10 | 4be7f710 | claude/x151-regen-ltmle_few_cluster-r10 | not started |
| 3 | L-A2R (rerun-3) | adaptive_iptw_pairing-r3 | daf64b25 | claude/x151-regen-adaptive_iptw_pairing-r3 | not started. Report must quote failure-accounting.csv's agreement line and agreement.csv's pd_known_arms_one_step rows. Once it starts cleanly, delete L-A2's scratch `adaptive-iptw-pairing/d4b3bda2e8f5` and worktree `x151-regen-adaptive_iptw_pairing` |
| 4 | L-A1 (rerun-4) | few_cluster_adaptive_learners-r4 | daf64b25 | claude/x151-regen-few_cluster_adaptive_learners-r4 | not started |
| 5 | X138 | p02c calibration, attempt 4 | tmle d59c86c8, plans 4eaad5da | claude/x138-calibrate-g | brief `rows/X138/brief-calibrate-laptop.md` on claude/x138-plan. Needs the laptop to itself for 15-20 h and `~/local-queue/HOLD`. Eric has paused Windows Update and set Best performance. Turning off Automatic Maintenance (HKLM) needs his elevated step |
| 6 | X141 C1 | selective resume | 874e935c | plans claude/x141-c1-results / -records | first point the uv junction `%APPDATA%/uv/python/cpython-3.13-windows-x86_64-none` at cpython-3.13.16 (Eric approved). Relaunch without `--fresh` and check that it reuses about 1,186 replicates in `adaptive-tmle-selective/90e9dd9345e8` |

To relaunch rows 1-4, make a copy of `queue2.sh` (as `queue3.sh`). Drop its first-line wait for
`f6/status.log`, set `ROWS="adaptive_iptw_pairing:declared:-r3
few_cluster_adaptive_learners:declared:-r4"`, and start it detached (`.cmd` + `Start-Process
cmd.exe -WindowStyle Hidden`). row.sh's hook runs `ld3r.sh`, which handles rows 1-2, before
adaptive_iptw_pairing-r3 while `~/x151-regen/ld3r.done` is absent. Then L-A1 runs.

## Waiting on the user

- Eric's elevated step for X138 (Automatic Maintenance off), at launch time.
- Approval to delete the old X141 launch folders `x141-c1-discarded-run2` (Documents and
  Projects) and run scratch `adaptive-tmle-trial/cbb2acb82e21`. The classifier blocked these.

## Expected relays

The X151 thread may send fixes for tmle_mar_arm_indexed_cvtmle-r4's gate failure, or new rerun
orders.

## Decisions taken

- 2026-12-13: Eric asked for regular local cleanup. The weekly scheduled task "cleverly local
  sweep" (`tools/local_sweep.py`, guide/studies.md) runs Mondays at 06:00. `~/local-queue/keep.txt`
  protects the X141 checkouts and the two_phase_tmle-r10 resume state.
- push.sh pushes logs only. A checkpoint copy needs `PUSH_CK=1`, because L-A2's checkpoints
  came to 3.9 GB.

## Next steps

1. Stay paused. Help only with the 0.2.11 release steps (tag, PyPI, Pages) if asked.
2. When Eric lifts the pause, resume rows 1-6 above in order.

## Do not redo

Every row in "Branches and commits" except two_phase_tmle-r10. X158-F6 npcausal rerun 2
(4cfe7f46), X158-F2 (144d44d7), X141 trial (claude/x141-c1-results), X138 laptop arm (956ea88a).

## Lost or uncommitted state

None. The two_phase_tmle-r10 progress lives in its run scratch on eudaimonia; it is not lost.
