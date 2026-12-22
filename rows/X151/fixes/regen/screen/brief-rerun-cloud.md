# Runner brief H: the other re-runs, on Claude Cloud and the laptop

> **Final at `RUN` = `4940e26bc9fcdb626c9f03544899c95fdf31a680`** (cleverly-tmle main, the merge of X151's library PR #1257). The plans
> commit to check out is in your task message.

**Reason for the reruns.** The list is `tests/canonical/reruns-pending.md` at `RUN`, less `drtmle_stratified`. Each is a
*fix* (it holds red keys the 0.2.12 constants are meant to clear) or *invalidated* (the change to its
standard errors can overturn its verdict). The studies in `recorded-before.md` stand and do not run.

Run-only, Sonnet at medium effort (the version the project instructions name at launch). Do not change code, seeds, thresholds, tests or replicate
counts, and do not rerun to change a result. Each runner reports once, at the finish or on a
failure, to the thread "Plan one consolidated study re-run"
(`cmsg_013CscbJrJhves7imeu355zq8XQNyGfm2nikdfntLahcTy`).

## Runners

Core-hours are from `../inventory.md`, except `learner_assessment_point`: the inventory says 0, but
its 2026-12-18 run pushed checkpoints for 5.3 hours on 4 cores. The H1 and H2 figures are
estimates; report a rate that points past 24 hours.

| runner | where | directories, in this order | core-h | wall |
| --- | --- | --- | --- | --- |
| H1 | cloud, 4 cores | `few_cluster_arm_means` (fix) | 64 | about 16 h |
| H2 | cloud, 4 cores | `few_cluster_floor_tmle` (fix) | 61 | about 15.5 h |
| H3 | cloud, 4 cores | `ctmle_oat_per_arm_parametric`, `few_cluster_floor_stacked`, `few_cluster_fold_variance`, `clustered_unequal_cvtmle`, `learner_assessment_reassignment`, `case_control_known_prevalence`, `case_control_known_prevalence_small`, `learner_assessment_point` (all fix) | 12, plus at least 21 for the last | 9 h or more |
| H4 | cloud, 4 cores | `multi_arm_tmle3` (invalidated), `omitted_variable_bound_plugin` with its `x26_crossfit_bias` diagnostic (invalidated) | 26, and the diagnostic's 3,000 draws (5 minutes) | about 7 h |
| L | laptop, Docker | `two_phase_tmle` 43 (invalidated), `ltmle_few_cluster` 12 (invalidated), `tmle_mar_arm_indexed_cvtmle` 3 (fix), `adaptive_iptw_pairing` 154 (fix) | 212 | about 13 h at 16 full cores, longer if throttled |

The laptop rows need R images, which do not build in the cloud. `few_cluster_point_estimands` has
its own brief, `brief-rerun-gcp.md`.

`drtmle_stratified` does not run. Refitted draws at `RUN` move its red standard error by 0.5%, and all
800 committed rows rescaled by that leave the gate at 0.056 against 0.05, so the change does not fix it.

**Reds to expect.** They are results, not faults:

- few-cluster keys at 6 clusters or fewer (an exception Eric accepted), and up to half of those at 7
  to 10 (`../../F5/v0212/forecast-v3.json`, block C: 48 of 117 held readings are not forecast to clear);
- `ctmle_oat_per_arm_parametric`, `tmle_mar_arm_indexed_cvtmle` (possibly from too wide to too narrow),
  `multi_arm_tmle3` and `omitted_variable_bound_plugin`, which sit near their bounds.

## Commands (cloud)

The scripts are in `rerun/` (this folder) and were tested on 2026-12-22 with a stand-in driver: a
killed run, a lost machine and a failed push. For each directory in turn, one at a time:

```bash
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q --detach <plans commit>
cat > /tmp/claude-0/rerun.env <<'ENVFILE'
export DIR=<directory> RUN=4940e26bc9fcdb626c9f03544899c95fdf31a680
S=/home/user/cleverly-beta-plans/rows/X151/fixes/regen/screen/rerun
ENVFILE
. /tmp/claude-0/rerun.env; bash $S/h_setup.sh      # must end with "set-up ok"
```

Smoke, a minute or two, never into the repository:

```bash
. /tmp/claude-0/rerun.env; . $S/h_env.sh; cd $R
$PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $W/smoke --jobs $JOBS $FLAGS
git -C $R status -s      # must print nothing
```

Two replicates decide nothing, so gate failures and a non-zero exit are normal here. The smoke passes
when `$W/smoke/manifest.json` exists. `h_start.sh` does not reuse its replicates.

Start it, then check with the second line until it prints `finished rc=…` (Bash timeout 600000):

```bash
. /tmp/claude-0/rerun.env; bash $S/h_start.sh
. /tmp/claude-0/rerun.env; bash $S/h_wait.sh
```

- **Keep the session active for the whole run; never end the turn mid-run.** Cloud machines restart
  when a session sits idle, and that kills the run.
- **Checkpoints** are pushed every 40 minutes by a loop beside the run, as tar parts on the plans branch
  `claude/x151-rerun-<directory>`. `h_wait.sh` prints the age of the last push the remote confirmed.
  Over 60 minutes: run `bash $S/h_push.sh` by hand as a background task, because a backlog
  can take longer than one foreground call. If that fails too, push the parts
  through the REST git data API (`guide/environment.md`) and say so in the report.
- **`stopped`** in the output: the process died. Run `h_start.sh` again. Finished replicates are reused.
- **After a machine restart:** write `rerun.env` again, run `h_setup.sh` (it restores the pushed
  checkpoints), then `h_start.sh`. Never pass `--fresh`.

## Finish

```bash
. /tmp/claude-0/rerun.env; bash $S/h_finish.sh <fix or invalidated>
```

It pushes the record to the cleverly-tmle branch `claude/x151-rerun-<directory>`. A non-zero `rc` with a
manifest is a red verdict: it is committed as it is, and you report its rows. A non-zero `rc`
without a manifest is a failed run: nothing is committed, and you report the end of the log. Open no
pull request: X151 reviews and registers, and removes the pending rows.

**Report:** per directory, the branch and last commit, the verdict lines of `run.log`, `stack.txt`, core
count, wall time and restarts.

**Scratch:** `/tmp/claude-0/x151-rerun` and the run caches `~/.cache/cleverly/runs/<slug>` of this brief's
studies. Delete the first once the row thread confirms receipt, and a cache when its study's
registration PR merges.

## Laptop rows

The local Remote Control thread runs these one at a time through its Study queue, in the table's
order. Follow `../runner-brief.md`, "The local machine", and its blocks, not the scripts above, with
these values:

- `RUN` and the branch `claude/x151-rerun-<directory>` of this brief; `J=16`;
- the environment in the worktree itself: `uv sync --frozen --extra dev --python 3.13`, with
  `UV_PROJECT_ENVIRONMENT` unset and `PY=$R/.venv/Scripts/python.exe`. Then run
  `rerun/stack_check.py $R`;
- no `windows_map_release.py` wrapper: its fix is in main;
- never `wait_run.py`: on Windows its liveness check would interrupt the run;
- a fresh empty `$O` before every relaunch, because the driver refuses a used one.

`tmle_mar_arm_indexed_cvtmle` is the shared form: copy `$O` into `$R/tests/canonical/$DIR/` before
committing. If an image does not build, stop and report. Do not drop the reference.
