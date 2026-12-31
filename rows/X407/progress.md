# X407 progress

## Current state

- State: Rev 1 ready for independent challenge.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: independent review of [the plan](plan.md) before implementation.

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: Reproduced on f692d5fe with probes/tilt_and_fitted_policy.py seed 3. Controls 1.752 and 2.145, pair ValueError (2 features, expected 3) via sequential.py:6336.
- 2026-12-30: probes/base.py tmle, 400 rows seed 3, static/tilt/fitted ordered grid. Five folds, iid and two cluster variances each lose 2/9 fits (both mixed orders, 6/6 exposures, zero of 21 other fit calls). Reverse says node 2 is not a policy node. No estimate, interval, support or warning for either error. Main separately withholds three fitted jackknife controls after fit (X369). Single fold 0/9 opaque failures, five explicit refusals. S3 stands. Designed share only, no usage data.
- 2026-12-30: Smallest trial, probes/check.py x369, applies existing conversion also to each child, leaving its regimen intact. Retain number and interval under existing gates. No option or change to experimental support.
- 2026-12-30: 2a Q1 before drafting. Seed 3 known P=.5 gives true q=(1/3,2/3). Need recover all three returns and match known policy. All three do, max IC gap 4e-15. IID 1.281607 [1.105629,1.456726], clustered 1.391920 IC [1.253124,1.530717], jackknife [1.128810,1.655031], 10 matched deletions and five fit calls. 2.984375 CPU seconds.
- 2026-12-30: Attack saved in grid.py, edges.py, hard.py, limits.py, collapse.py. Six of 49 five-fold ordered pairs fail, all tilt × fitted/tuned. Exact one-hot needs the existing rule collapse on the newly reached plans (1.079557 vs 1.086081, then exact). Weighted reverse, 15 deletions, saved contrast -0.667307. Four missing/sample-law refusals now before callbacks. Population repeats both orders agree. Continuous jackknife independently refused.
- 2026-12-30: studies.py scanned 250 registered manifests, 615 scenarios and 191496 small CSV rows. 35 tilt-only module sets, 6 dependent-only, 209 neither, 0 overlap, 0 row hits. No studies to run. Smoke 0.000829 CPU-h. point.py deterministic oracle also matched both orders through 20 deletions.
- 2026-12-31: Rev 1 written. guards.py matched nonconvergence and population cluster curve, frozen zero-mass fold refused with no calls. plans_check returned zero errors and five archive warnings.
