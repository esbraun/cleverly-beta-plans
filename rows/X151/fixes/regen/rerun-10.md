# X151 F1+F5 regen: rerun batch 10 (local L-D3: two_phase_tmle, ltmle_few_cluster)

Both L-D3 rows stopped at `daf64b25` (`rerun-4.md`) on harness gaps, with no artifact changed.

- `two_phase_tmle-r4` finished its Python phase (about 3 h) and stopped in the reference on a
  missing `samples.csv.gz`: its `draw_and_fit` returns rows only, and before this fix only
  `--reference-only` re-drew the per-scenario `txshift` inputs from the `reference_sample` hook.
  Its smoke also failed (`a reference prefix must be an integer in [2, 2]; got {'shift': 1200}`).
  cleverly-tmle `4be7f710c6` fixes both: a full run now re-draws the declared shift prefix (1,200
  replicates) exactly as the reference-only run does, and a smoke cuts each prefix to its count.
  Witness test `test_a_full_run_whose_fit_writes_no_samples_pairs_the_redrawn_inputs`.
- `ltmle_few_cluster-r4` stopped after 55 s on `tmle_crossfit at J = 30 reports reference_df
  24.78...`: the property harness asserted exactly `J - 2`, which X151 F1's effective-cluster df
  (`max(K_df - 2, 1)`) is below at unequal sizes. cleverly-tmle `7cb27a80ae` (already used by the
  cloud FR rerun) accepts any df in `[1, J - 2]`; `daf64b25` predates it.

Both assertions only raise; neither changes a row a completed run wrote.

Model: the local Remote Control queue thread. Report to the X151 row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` once per row, at finish or failure.

## Rows and RUN

```bash
RUN=4be7f710c6c2629ef4d22749e8448c4aaa6f7ee9
BR=claude/x151-regen-$SLUG-r10   # new results branch in cleverly-tmle
```

| runner | rows (order) |
| --- | --- |
| L-D3R | `two_phase_tmle`, `ltmle_few_cluster` |

Queue it after the L-D4 rows already running (`tmle_mar_attributable`,
`tmle_mar_arm_indexed_cvtmle`, then `ctmle_derivative`, `ctmle_sequences`, which stay at
`daf64b25`: nothing they read changed since). L-A2R and L-A1 are unchanged.

`two_phase_tmle` needs Docker running with the `cleverly-txshift:0.4.0` image (built on first use
from `tests/canonical/txshift`). Its resume key includes `HEAD`, so the `daf64b25` scratch is not
reused: delete it once the new run starts cleanly. Expect about 3 h of Python phase, then the
reference on 1,200 shift draws.

## How

Follow `runner-brief.md` ("The local machine" and "Local rows on Windows") exactly, with `RUN`
and `BR` above: a fresh worktree at `RUN`, its own venv, an empty output folder, Docker running,
and the wrapper form (`windows_map_release.py`). Smoke first, as the brief says. A non-zero exit
is reported with its traceback, never rerun.
