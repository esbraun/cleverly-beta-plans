# X342 progress

## Current state

- State: both studies registered and scope changes merged. The two study records now have seven verified clause witnesses. The interval screen needs no exception for the diagnostic label. Its counts and verdicts stay the same. The scope checks cover same-number controls, the study citations and the T12 limits.
- Branches: `claude/project-thread-2mor0p` in cleverly-tmle. CI repair at `4e5fb952`.
- Open PRs: none. [cleverly-tmle #1330](https://github.com/esbraun/cleverly-tmle/pull/1330) passed CI and merged at `9147709c`.
- Running jobs: none on the PR. No study was started by the CI repair.
- Open decisions: none for the CI repair.
- Next step: Confirm close-out with the row owner and archive when complete.

## Study results

| study | commit | result | reading by the plan's rule |
| --- | --- | --- | --- |
| S1 `band-t-reference-stochastic` | `ecb21b2d` | all green; `t` band 0.945 (99% interval 0.937 to 0.953), normal 0.939, pointwise 0.667 | `G08.in_sample` keeps the `band` kind for static and stochastic plans, and cites S1 |
| S2 `in-sample-design-width-clusters` | `56041a75` | all green; `j68_wide` read narrow as it must (SE ratio 0.787, coverage 0.886) | `studied_clusters` returns 40, so `T12` keeps `StudiedDesign(3, 40, "clusters")` and cites S2 |

## Log

One dated entry per step, newest last.

- 2026-12-25: row opened.
- 2026-12-25: all five effects reproduced, pilots run ([scripts and numbers](pilot/)), plan rev 1.
- 2026-12-25: plan review (0 blocker, 3 major), plan rev 2.
- 2026-12-25: repeat review (0 blocker, 0 major, 3 minor, 2 nit), plan rev 3. Plan phase done.
- 2026-12-25: implementation phase claimed.
- 2026-12-25: S1 and S2 declared. Plan rev 4 records two departures made before any run: S1's primary has 2,800 replicates, not 1,000,
  and a red pointwise control narrows `G08.in_sample` like a red band.
- 2026-12-25: design review (0 blocker, 2 should-fix, 4 nit) and repeat (0, 0, 3 nit), all answered.
- 2026-12-25: S1 and S2 ran on one cloud runner (13 and 35 minutes, no restart). Every gate passed. The declared pairs stand.
