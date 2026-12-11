# X151 F1+F5 regen: rerun batch 4 (local queue: L-D1 remainder, L-D2 to L-D4, L-A1)

L-D1's `drtmle_mar_multi_arm` and L-D2's `adaptive_iptw` stopped in their property phase on
`simultaneous.py`'s joint-control assertion ("covered=True but the statistic ... is outside the
critical value 1.95996398"). This is a harness gap already fixed after `9029c60e`: under the
X151-F5 leverage correction a pointwise interval reads a Student t at the leverage df, and at
`9029c60e` the joint control compared its statistic with `z`. cleverly-tmle `48b65a74d3` maps the
statistic through its own t tail (`_normal_equivalent`), so the indicator and the statistic agree.
The cloud rerun rows (S1R, S1R2) already ran with it; the local queue was still pinned to
`9029c60e`. The assertion only raises: it never changes a recorded result, so every row that
finished with exit 0 at `9029c60e` (including L-D1's `drtmle_stratified`) stands.

Checked at `daf64b25`: all 2,400 `drtmle_mar_multi_arm` calibration fits give a pointwise reading
of exactly the critical value at both interval limits of every estimand (the assertion cannot
fire), on the cloud sandbox.

Model: the local Remote Control queue thread. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once per runner, at finish or failure.

## Rows and RUN

Every local row not yet collected runs at the same commit as L-A2R:

```bash
RUN=daf64b25564789555bce9b1fef1b4aead84dd2be
BR=claude/x151-regen-$SLUG-r4   # new results branch in cleverly-tmle
```

| runner | rows (order) |
| --- | --- |
| L-D1R | `drtmle_mar_multi_arm` |
| L-D2 | `adaptive_iptw`, `drtmle_composite`, `drtmle_oat_per_arm_strata_missing`, `drtmle`, `drtmle_oat_per_arm`, `multi_arm_drtmle` |
| L-D3 | `two_phase_tmle`, `ltmle_few_cluster` |
| L-D4 | `tmle_mar_attributable`, `tmle_mar_arm_indexed_cvtmle`, `ctmle_derivative`, `ctmle_sequences` |
| L-A2R | unchanged (`rerun-3.md`, already at this RUN) |
| L-A1 | `few_cluster_adaptive_learners` |

Each is a full refit: the resume key includes `HEAD`, so the `9029c60e` checkpoints of
`drtmle_mar_multi_arm` (`789a5a0a7671`) and `adaptive_iptw` are not reused; delete them once the
row restarts cleanly. Images, timings and the queue order of `runner-brief.md` are unchanged.

## How

Follow `runner-brief.md` ("The local machine" and "Local rows on Windows") exactly, with `RUN`
and `BR` above: a fresh worktree at `RUN`, its own venv, an empty output folder, Docker running,
and the wrapper form (`windows_map_release.py`). A non-zero exit is reported with its traceback,
never rerun.
