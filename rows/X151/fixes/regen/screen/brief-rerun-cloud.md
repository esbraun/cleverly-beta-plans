# Runner brief H: the other re-runs, on Claude Cloud and the laptop

> **DRAFT. Do not launch.** It launches only when `RUN` is filled in (C, the merge commit of
> X151's library PR), the row thread has settled the "if X151 names it" rows, and the Opus design
> review of this brief is answered.

**Reason for the reruns.** Rows marked *fix* hold `CLAIMS["X151-F5"]` red keys that the 0.2.12
constants are meant to clear. Rows marked *invalidated* are the two pending rows whose leverage and
cluster corrections are first-order (`rerun-rule-scope.md`). No other study runs: a study that the
change only moves stands.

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
| H4 | cloud, 4 cores, **only the rows X151's library PR names** | `few_cluster_floor_ltmle` 19, `few_cluster_arm_means_ltmle` 4.8, `few_cluster_crossfit_ltmle` 0.9, `few-cluster-confirm` 1.5 | 0 to 26 | up to 7 h |
| L | laptop, Docker | `two_phase_tmle` 43 (invalidated), `ltmle_few_cluster` 12 (invalidated), `drtmle_stratified` 51 (fix), `tmle_mar_arm_indexed_cvtmle` 3 (fix), `adaptive_iptw_pairing` 154 (fix) | 262 | about 16 h at 16 full cores, longer if throttled |

The laptop rows need R images, which do not build in the cloud. `few_cluster_point_estimands` has
its own brief, `brief-rerun-gcp.md`.
`continuous_time_longitudinal` (16 core-h) is out: X151's last re-run list dropped it (`../rerun-9.md`),
and main holds no pending row for it. It joins H4 only if X151's PR names it; the scripts handle it. Studies that X151 promotes, or that an audit row classes as
rerun before launch, are added to H4 by the row thread.

## Commands (cloud)

The scripts are in `rerun/` (this folder) and were tested on 2026-12-22 with a stand-in driver: a
killed run, a lost machine and a failed push. For each directory in turn, one at a time:

```bash
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q --detach <plans commit, filled in by the row thread>
cat > /tmp/claude-0/rerun.env <<'ENVFILE'
export DIR=<directory> RUN=<C, filled in by the row thread>
S=/home/user/cleverly-beta-plans/rows/X151/fixes/regen/screen/rerun
ENVFILE
. /tmp/claude-0/rerun.env; bash $S/h_setup.sh      # must end with "set-up ok"
```

Smoke, a minute or two, never into the repository (not for `few-cluster-confirm`):

```bash
. /tmp/claude-0/rerun.env; . $S/h_env.sh; cd $R
$PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $W/smoke --jobs $JOBS
git -C $R status -s      # must print nothing
```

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
