# X99 progress

One dated entry per step, newest last.

- 2026-11-29: row opened.
- 2026-11-29: cloud source audit (`sources.md`): Vansteelandt and Joffe (2014) and Lewis and Syrgkanis (2021) read; both target the coefficients of a correct blip model. Working route: the history-adjusted MSM projection at node t through the shipped pooled MSM TMLE. Six readings sent to the local research thread (`/mnt/project-files/x99/source-request.md`), due as `sources-local.md`.
- 2026-11-29: plan rev 1 (`plan.md`, design numbers `design_numbers.py`): BlipProjection, a sub-panel run of the shipped pooled MSM pass per node plus a pre-node targeting stage for censoring before t; sources-local read (reduction [HA1] App. 1 Thm 1, TMLE [P14] 2.3/3.4/3.5, the join derived and Gateaux-checked); study `blip-projection` about 140 CPU-h, cloud.
- 2026-11-29: plan rev 2 answering review 1 (all 21 findings adopted): $w^{obs}$-weighted stage-A learners with $1/\hat{\bar\pi}$ in the loss only, fold-wise stage-B initials then pooled targeting, unwindowed stage B, pre-node robustness tests and cells D-$\pi$/D-R, P0 for the SNM comparison, R = 4,400; study about 140 CPU-h (175 with contingency), cloud.
- 2026-11-29: plan rev 3 answering review 2 (all 10 findings adopted): M14 shift outside the fluctuation span (gap 0.13 SD, computed), joint Wald rows by the shipped calibration_coverage rule with R = 4,400 held for a 2% SE understatement, El rebuilt on the survival law, a spline and booster in N-sl's stage-B library with a design-test SE-ratio bound, stage-B initial clipping; study about 171 CPU-h (214 with contingency), cloud.
