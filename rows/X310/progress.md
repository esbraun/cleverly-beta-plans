# X310 progress

## Current state

- State: pilot phase. The scratch driver `rows/X310/pilot/x310_pilot.py` (plan 5.1, items 1-7 and
  the per-record output) and its reader `x310_read.py` are written and smoked here (two draws per
  estimator x arm, and six on the finite-law cells; every fit ran, none failed; the resume path
  works). The runner brief is `rows/X310/pilot/runner-brief.md`: three Claude Cloud Sonnet
  runners, shards 1/3-3/3, about 21 CPU-h each, about 7-8 h to a pushed result.
- Pins: cleverly-tmle `fbfcb136` (main); driver at plans `95591cf0` (sha256 in the brief).
- Branches: plans `claude/project-thread-cb7r4n` (this phase's plans PR); checkpoint branch plans
  `claude/x310-pilot-ckpt` (records land in `ckpt/x310-pilot/shard-<i>/`). No cleverly-tmle branch
  yet; the declaration branch will be `claude/x310-two-fold`.
- Running jobs: the three pilot runners once the coordinator starts them. Scratch (on each
  runner): `/home/user/x310-run`, `/home/user/x310-ckpt`; the brief deletes both.
- How to read: when all three shards report, pull the checkpoint branch and run
  `PYTHONPATH=<tmle>/src:<tmle> python rows/X310/pilot/x310_read.py --inputs
  <ckpt>/ckpt/x310-pilot/shard-1 <ckpt>/ckpt/x310-pilot/shard-2 <ckpt>/ckpt/x310-pilot/shard-3
  --output <scratch>` at the pin, then commit `summary.md` and `summary.json` to
  `rows/X310/pilot/results/`.
- Design notes for rev 6 (from the probes and the smoke; the pilot measures them):
  - Library choices the plan left open, made in the driver: L-pt and L-long's degree-2 and
    spline members are ridge-penalized (the unpenalized logistic GLMs separated at 250 rows and
    were dropped from the ensemble); the booster is scikit-learn's early-stopped
    `HistGradientBoosting` at 32 bins (at the default 255 bins a 250-row fold bins at distinct
    values and a 450-row fold at weighted quantiles, so the learner changed with K). Law N keeps
    `study_super_learner()` (CatBoost).
  - The IPSI adaptive truths are a product Gauss-Hermite rule (48 nodes per axis) instead of plan
    5's Monte Carlo: it reproduces `make_longitudinal`'s static truths exactly and matches a
    2e6-unit Monte Carlo of the tilted law within one MC SE.
  - On the finite law, `CellMeans` at 250 training rows can estimate a cumulative factor of 0,
    and when `g_bounds` truncates more than 5% of a node's scored rows LTMLE and SDR withhold the
    SE (`truncated_cumulative_plugin`); IPSI and SDR also report `out_of_range_plugin`. The
    smoke saw both, mostly at k2 and k2r11. The reader counts withheld SEs per K: rev 6 must say
    how G1 and G-r treat a draw whose fit withholds its SE.
  - The rate criterion B <= 0.2 SE looks out of reach at n = 500 for every adaptive arm on the
    smoke's two draws (TMLE B about 2 SE; LTMLE 0.5-1; SDR and IPSI 0.3-2.4; law N's conservative
    bound far above 1). If the pilot confirms it, no adaptive arm decides, and rev 6 must either
    find a library that reaches it or restate the criterion; that is a design-review question.
  - IPSI fits on both laws read `experimental` (the support key); the reader tabulates labels
    per K.
- Pilot status, 2026-12-22 00:47Z: on schedule, no change to shards. Pushed: `blip:ad` and `ipsi:ad`
  300 of 300, `sdr:ad` 248 of 300. Two of 1,500 `blip:ad` k2 fits refused (a class with one member). `ltmle:ad` and `tmle:ad` follow, then the
  `cs` cells in minutes. Expected finish about 01:40Z (shards 1, 3) and 02:20Z (shard 2).
- Rev 6 draft: `rows/X310/plan-rev6-draft.md` (unreviewed), from the partial pilot and a 300-draw
  preview of the `cs` cells on the smoke seeds. It replaces the r gate, the rate criterion and the
  finite law, and lists what remains.
- Open decisions: none for Eric yet.
- Next step: when the runners report, read the full pilot, run the R2_hat supplement, and finish the
  draft's "Still to do" list; then the Opus design review.

## Log

One dated entry per step, newest last.

- 2026-12-21: row opened.
- 2026-12-21: plan rev 1.
- 2026-12-21: plan review 1 (revise); plan rev 2.
- 2026-12-21: plan review 2 (revise); plan rev 3.
- 2026-12-21: plan review 3 (revise); plan rev 4.
- 2026-12-21: plan review 4 (revise); plan rev 5.
- 2026-12-21: plan review 5 clean (implement); minors folded.
- 2026-12-21: pilot driver and reader written and smoked; runner brief (3 shards); checkpoint branch `claude/x310-pilot-ckpt`.
- 2026-12-22: partial pilot read (three adaptive cells); plan rev 6 drafted.
