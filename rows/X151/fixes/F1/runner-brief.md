# Runner brief: X151-F1 registered study `cluster-mass-concentration`, shard `<I>` of 4

PRIORITY: fix study.

**Placement.** Cloud, four run-only runner threads (Sonnet, medium effort): shards 1 to 4, one
thread each, started together. Each shard is 302 units and 60,400 replicates (shard 2: 303 and
60,600), about 2.29 core-hours: about 35 to 45 minutes of work on 4 cores, plus about 30 minutes to set up and push.
Expected: results pushed about 1.5 hours after launch. The whole study is 241,800 replicates,
about 9.2 core-hours (196,600 point fits at 0.141 CPU-seconds, 39,800 LTMLE at 0.109, 5,400 JK1
at 0.170, measured at `RUN` on a 4-core container, one thread a process).
Declaration: `tests/studies/cluster_mass_concentration.py` (module docstring) at `RUN`, with
`cluster_mass_concentration_laws.py`, `cluster_mass_concentration_rule.py` and
`cluster_mass_concentration_inputs.json`. Plan: [plan.md](plan.md), section 8 and 4a.

You run exactly this brief. You never change code, thresholds, seeds, cells, tests, artifacts, the
replicate counts or any file the run reads; you never pass `--reps`, `--smoke`, `--cells` or
`--head`; you never delete or edit a unit file; and you never rerun anything to change a result.
You may commit the files the run writes (unit files and your log) and push them. If a step fails
in a way this brief does not cover, stop and report to the row thread.

**Keepalive (mandatory).** The cloud machine restarts when a session sits idle, and the restart
kills background jobs. So keep your session active for the whole run with foreground
sleep-and-check polling every few minutes (section 5), and never end your turn while the run is
going. After any restart, resume from the checkpoints (section 7). Push checkpoints and partial
results to your branch during the run, at least hourly, and once at the end (section 6). Each
check prints one short status line, not a log tail. If the shell refuses a foreground
`sleep 300`, use the fallback in section 5; never end your turn to wait.

**Report.** One report, at finish (section 8) or at a failure this brief does not cover, to the
row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`. Nothing else goes to it
except the first-checkpoint rate warning of section 4.

## 0. Values (set `I` to your shard number, 1 to 4)

```bash
I=<1, 2, 3 or 4>
RUN=a8e33bfe54560aaab0459c1cd89ac5bfeda4e109  # cleverly-tmle commit holding the study and the library change
PLANS=/home/user/cleverly-beta-plans # the plans clone (clone github.com/esbraun/cleverly-beta-plans if absent)
CTMLE=/home/user/cleverly-tmle       # the cleverly-tmle clone (clone github.com/esbraun/cleverly-tmle if absent)
S=/tmp/claude-0                      # scratch root
LIB=$S/x151-cmc-run                  # cleverly-tmle worktree at $RUN, detached (never write into it)
O=$S/x151-cmc-out                    # unit files (the checkpoints), under $O/a8e33bfe5456/<cell>/
LOG=$S/x151-cmc-shard$I.log          # run log, outside $O
P=$S/x151-cmc-push-$I                # plans worktree, on the results branch
BR=claude/x151-f1-cmc-results-shard$I  # results and checkpoint branch of this shard (plans repo)
D=rows/X151/fixes/F1/cmc
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$LIB/src:$LIB
PY=$CTMLE/.venv/bin/python
```

Results go to your own plans branch `$BR` (not the row thread's branch), under
`$D/result/units/`: four runners and the row thread pushing to one branch would collide.

Shell variables do not persist between your commands: put section 0's block at the top of every
command you run.

## 1. Set up (also after every restart)

```bash
mkdir -p $S
git -C $PLANS worktree prune; git -C $CTMLE worktree prune   # forget worktrees a restart deleted
git -C $CTMLE fetch origin
[ -d $LIB ] || git -C $CTMLE worktree add --detach $LIB $RUN
git -C $LIB rev-parse HEAD                     # must print $RUN
git -C $LIB status --porcelain --untracked-files=no   # must print nothing
# the venv: use $CTMLE/.venv if it exists; otherwise create it once:
[ -x $PY ] || (cd $CTMLE && uv venv && uv pip install -e ".[dev]")
cd $LIB && $PY -c "import cleverly, sklearn, scipy, pandas; print(cleverly.__file__)"   # must print $LIB/src/cleverly/__init__.py
nproc --all                                    # note it for the report
```

Do not switch the branch of `$CTMLE` (other jobs use it). If another job already holds `$LIB` at
`$RUN`, use it as is.

## 2. Restore checkpoints (also after every restart)

```bash
mkdir -p $O
git -C $PLANS fetch origin
if git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null; then
  git -C $PLANS fetch origin $BR
  [ -d $P ] || git -C $PLANS worktree add -B $BR $P origin/$BR
  git -C $P pull --ff-only origin $BR
  [ -d $P/$D/result/units ] && (cd $P/$D/result/units && find . -name '*.npz' -exec cp -n --parents {} $O/ \;)
else
  [ -d $P ] || git -C $PLANS worktree add -B $BR $P origin/claude/project-thread-rnoq4v
fi
cd $LIB && $PY -m tests.studies.cluster_mass_concentration status --output $O --shard $I/4
```

`cp -n` never overwrites a unit file already in `$O` (its "non-portable" warning is harmless). A
unit in flight is written to a temporary file and renamed when complete, so only complete units
carry `.npz`. The status line reads
`shard <I>/4 at a8e33bfe5456: units <done>/302, replicates <done>/60400` (shard 2: `/303` and `/60600`); the directory name
`a8e33bfe5456` must appear (it is `$RUN`'s first 12 characters, the checkpoint key).

## 3. Launch

```bash
cd $LIB && nohup $PY -m tests.studies.cluster_mass_concentration run --output $O --shard $I/4 --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 30; tail -n 2 $LOG
```

The first log line prints the provenance; it must show `'head': '$RUN'` (the full hash),
`'dirty': False`, `'cleverly_path': '$LIB/src/cleverly/__init__.py'` and
`'seed_prefix': 'cmc:'`. The run guard refuses to start on a dirty tree or without a commit; if it
refuses, stop and report. Each finished unit logs one line
(`<time> <n>/302 <cell> <a>-<b> cpu/rep <s>s errors <k>`); a unit is written atomically when all
its replicates (at most 200) are done, so a restart loses at most the units in flight. The units
run most expensive first, so the first lines come after a few minutes.

## 4. Check at the first checkpoint

About 15 minutes after launch, compare with the measured rate: on 4 cores a shard does about
1,700 replicates a minute (0.136 core-seconds a replicate on average), so about 25,000 replicates
at 15 minutes (the status counts finished units only, and the costly units run first, so expect
less). If the status shows under 12,000, tell the row thread with your measured rate and
`nproc --all`, and keep running.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `shard <I>/4 finished`:

```bash
sleep 300; cd $LIB; pgrep -f "cluster_mass_concentration run --output $O" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($PY -m tests.studies.cluster_mass_concentration status --output $O --shard $I/4) | $(tail -n 1 $LOG | cut -c1-120)"
```

If `sleep 300` is refused or cut short, replace it in the same command with
`$PY -c "import time; time.sleep(290)"`; if that is refused too, use `sleep 50` (or
`$PY -c "import time; time.sleep(50)"`) and print a status line every sixth check, or wait in a
bounded loop: `end=$((SECONDS+290)); while [ $SECONDS -lt $end ]; do $PY -c "import time; time.sleep(10)"; done`.
The aim is the same: a foreground command at least every five minutes, and your turn never ends
while the run is going.

One line per check. If the process is DEAD before `finished`, read the last 20 lines of `$LOG`
once: after a machine restart go to section 7; after a Python exception, relaunch once (section
3); if it dies again with the same exception, push (section 6) and report to the row thread
without changing anything. A replicate whose fit raises is not an error of the run: it is recorded
in the unit file and counted in the log line's `errors`.

## 6. Push checkpoints (during the run, and after it finishes)

```bash
mkdir -p $P/$D/result/units && (cd $O && find . -name '*.npz' -exec cp -n --parents {} $P/$D/result/units/ \;) \
  && cp $LOG $P/$D/result/shard$I.log
cd $P && git add -f $D/result && git commit -q -m "X151-F1 cmc shard $I/4: $(cd $LIB && $PY -m tests.studies.cluster_mass_concentration status --output $O --shard $I/4)" \
  && git push -q origin $BR && git log --oneline -1
```

When to push: run this section after the 4th poll of section 5 (about 20 minutes after launch),
then after every 6th poll after that (every 30 minutes at most), and once after the run
finishes. Each push carries every checkpoint (finished unit file) and the partial log so far.
`-f` adds files the repo's ignore rules would skip. When no unit finished since the last push,
`git commit` prints "nothing to commit" and exits non-zero, so the chain stops before
`git push`: that is harmless. If the push fails on the network, retry it up to four times, 2, 4,
8 and 16 seconds apart. If it is rejected (non-fast-forward), run
`git -C $P fetch origin $BR && git -C $P merge --no-edit FETCH_HEAD` and push again. Never write
into `$LIB`, whose state the run guard reads. If `git push` fails server-side ("commit_refs"),
push the files through the REST git data API (guide/environment.md, "Cloud sessions").

## 7. After a restart

The restart kills the run and may clear `/tmp`. Run sections 0, 1, 2 and 3 again in that order:
section 2 copies every pushed unit file back into `$O`, and the run skips every unit whose file
exists, so only unpushed and in-flight units are fitted again (same seeds, same results). Then
return to section 5.

## 8. Finish

When the log reads `shard <I>/4 finished`:

```bash
cd $LIB && $PY -m tests.studies.cluster_mass_concentration status --output $O --shard $I/4   # units 302/302, replicates 60400/60400 (shard 2: 303, 60600)
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
```

Push (section 6), then send the one report to the row thread: the branch `$BR`, the final commit
hash, the status line, the errored-replicate count, `nproc --all` and the wall time. Do not run
`summarize` and do not read the unit files' contents: the row thread merges the four branches'
`$D/result/units/` into one directory and runs
`python -m tests.studies.cluster_mass_concentration summarize --output <merged> --json $D/result/summary.json`
at `$RUN`. Open no PR.

After the row thread confirms receipt, delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P
rm -rf $O $LOG
# only if you created it in section 1 and no other job uses it:
git -C $CTMLE worktree remove --force $LIB
```

Scratch: `/tmp/claude-0/x151-cmc-run`, `/tmp/claude-0/x151-cmc-out`,
`/tmp/claude-0/x151-cmc-shard<I>.log`, `/tmp/claude-0/x151-cmc-push-<I>`; about 50 MB of unit
files a shard.

# Part 2: the regeneration runs the F1 library change moves

**Superseded 2026-12-10** by `../regen/runner-brief.md`, the joint F1 + F5 regeneration at the F5
head. Do not launch G1 to G11 from this part.

These are separate runner jobs, one thread per row of the table (or per shard where a row has
shards), launched by the row thread after the four `cluster-mass-concentration` shards. The same
rules hold: no code, threshold, seed or replicate edits, no reruns to change a result, foreground
polling every few minutes for the whole run, checkpoints pushed at least hourly, one report at
finish or failure to the row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`.

**Values and set-up (every regeneration job).**

```bash
SLUG=<the study slug of the row>; DIR=<its canonical directory>
RUN=a8e33bfe54560aaab0459c1cd89ac5bfeda4e109
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans; S=/tmp/claude-0
R=$S/x151-regen-$SLUG                # its own worktree: a declared run copies its artifacts into it
O=$S/x151-regen-$SLUG-out            # empty scratch --output, outside the repository
LOG=$S/x151-regen-$SLUG.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$R/src:$R
PY=$CTMLE/.venv/bin/python
git -C $CTMLE fetch origin
[ -d $R ] || git -C $CTMLE worktree add -b x151-regen-$SLUG $R origin/claude/project-thread-rnoq4v
git -C $R rev-parse HEAD @{u}        # both lines must be equal; if HEAD is not $RUN, ask the row thread which commit to run
mkdir -p $O; cd $R
```

A declared run refuses to start unless `cleverly` is imported from `$R/src`, the tree is clean,
`HEAD` equals its pushed upstream and every thread variable is 1; that is why each job has its own
worktree on a tracking branch, and why nothing is ever written into `$R` before the run ends. The
driver checkpoints each replicate under `~/.cache/cleverly/runs/<resume key>/checkpoints`
(`tests/canonical/regenerate.py`, `runs_root`). A crashed or restarted run resumes from them when
the same command runs again with a new empty `--output`; `run.log` records what it reused.

Smoke first, about a minute, into a separate directory:
`$PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $S/x151-smoke-$SLUG --jobs 4`.
A smoke run is refused nothing and writes nothing into the repository.

**Push checkpoints during the run** (hourly, through a plans worktree on the job's results
branch, so `$R` stays clean):

```bash
P=$S/x151-regen-push-$SLUG; BR=claude/x151-f1-regen-$SLUG; Q=rows/X151/fixes/F1/regen/$SLUG
[ -d $P ] || { git -C $PLANS fetch origin; git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null \
  && git -C $PLANS worktree add -B $BR $P origin/$BR || git -C $PLANS worktree add -B $BR $P origin/claude/project-thread-rnoq4v; }
mkdir -p $P/$Q/runs && cp -rn ~/.cache/cleverly/runs/. $P/$Q/runs/ && cp $LOG $P/$Q/
cd $P && git add -f $Q && git commit -q -m "X151-F1 regen $SLUG: checkpoint" && git push -q origin $BR
```

After a restart: rerun the set-up block, copy the pushed checkpoints back
(`mkdir -p ~/.cache/cleverly/runs && cp -rn $P/$Q/runs/. ~/.cache/cleverly/runs/`), make a new
empty `$O` (`O=$S/x151-regen-$SLUG-out2`, and so on) and relaunch the same command.

**Finish.** The artifacts are then in `$R/tests/canonical/$DIR/`. Commit them on the cleverly
repo and push to the job's own branch:
`git -C $R add -A tests/canonical/$DIR && git -C $R commit -m "Regenerate $SLUG at $RUN (X151-F1)" && git -C $R push origin HEAD:claude/x151-f1-regen-$SLUG`.

**Reference container.** clustered-few-cluster-tmle pairs with R `ltmle` 1.3-0 in the Docker
image `cleverly-ltmle-reference:1.3-0`, which the driver builds from `tests/canonical/ltmle`. Its
runner needs Docker; if `docker info` fails, report to the row thread before launching. No other
row below starts a container.

Default command (`J` = `$(nproc --all)`):

```bash
nohup $PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $(nproc --all) >> $LOG 2>&1 &
```

Costs are the committed records' measured runs, in core-hours (wall times x jobs, rounded).

| study | `DIR` | command | cost |
| --- | --- | --- | --- |
| clustered-few-cluster-tmle | `ltmle_few_cluster` | default | about 12 (2,756 s wall at 16 jobs) |
| clustered-unequal-cvtmle | `clustered_unequal_cvtmle` | default | about 1.3 |
| continuous-time-longitudinal | `continuous_time_longitudinal` | three shard jobs, `--shard i/3` added to the default with `O=$S/x151-regen-$SLUG-out-$i`; then, on one machine, `$PY -m tests.canonical.$DIR.regenerate --output $S/x151-regen-$SLUG-merged --merge <O1> <O2> <O3>` | about 16 measured (6,909, 5,525 and 2,134 s wall at 4 jobs); `regenerate.py` budgets 159.5 CPU-h, 53.2 a shard |
| few-cluster-confirm | (no canonical directory) | `$PY -m tests.studies.few_cluster_confirm run --output $O --jobs $(nproc --all)`, then `... summarize --output $O`; push `$O`'s summary files (not `rows-0.csv.gz`) to the plans repo under `rows/X151/fixes/F1/regen/few-cluster-confirm/` | about 1 to 2 (3,000 draws in each of 56 fit cells, about 0.03 s a fit, one fit serving four estimands, plus the oracle curves); no resume, so a restart reruns it |
| few-cluster-floor-stacked | `few_cluster_floor_stacked` | default | about 3 |
| few-cluster-floor-tmle | `few_cluster_floor_tmle` | default | about 61 (15.3 h wall at 4 jobs) |
| few-cluster-point-estimands | `few_cluster_point_estimands` | default (the primary, 3,000 draws) | under 0.1 |
| few-cluster-point-estimands, property rerun | (the property record of `few_cluster_point_estimands`) | run after the `cluster-mass-concentration` verdict is in: 96 shard jobs, `$PY -m tests.studies.few_cluster_point_estimands --stream property --replicates 8000 --shard I --shards 96 --output <out> --scratch <scratch>` for `I` = 1 to 96 (spread over the available runners), then, on one machine, the same command with `--combine` over the 96 outputs; the shard, scratch and combine layout follow plans `rows/X54/property-brief.md`. Push the combined property record with the regenerated primary | about 919 CPU-h (`property-timing.csv`; 419 of it on the `unequal_*` laws F1 moves, but the record is one declared run, so every key reruns). Runners follow `property-brief.md` |
| learned-rule-stacked | `learned_rule_stacked` | `$PY -u -m tests.canonical.learned_rule_stacked.regenerate --jobs 4 --output $O` (RM30 run form; its README) | about 8.7 (allow 3 hours on 4 cores) |
| replicate-weight-tmle | `replicate_weight_tmle` | two shard jobs, `--shard i/2` added to the default; then `--output <new> --merge <O1> <O2>` (the merge fits the primary, 0.2 CPU-h) | about 53 (23,186 and 24,713 s wall at 4 jobs); budget 62 CPU-h |
| few-cluster-adaptive-learners | `few_cluster_adaptive_learners` | default | about 376 (84,634 s wall at 16 jobs); its README projected 279 CPU-h. Use the largest runner available |
| few-cluster-arm-means | `few_cluster_arm_means` | default | about 64 (16 h on 4 cores) |
| few-cluster-arm-means-cross-fitted-ltmle | `few_cluster_arm_means_ltmle` | default | about 4.8 |
| few-cluster-cross-fitted-ltmle | `few_cluster_crossfit_ltmle` | default | about 0.9 |
| few-cluster-floor-cross-fitted-ltmle | `few_cluster_floor_ltmle` | default | about 19 (4.7 h on 4 cores) |
| case-control-known-prevalence (grid row `T-case-control.design-ii`) | `case_control_known_prevalence` | default | about 0.7 |

Total: about 1,539 core-hours (corrected 12-09: the property rerun refits all 736 keys, 919 CPU-h, not only the 419 of the moved laws), dominated by the point-estimands property rerun (919),
few-cluster-adaptive-learners (376), few-cluster-arm-means (64), few-cluster-floor-tmle (61) and
replicate-weight-tmle (53). The property rerun starts only after the
`cluster-mass-concentration` verdict, so a red reading there is diagnosed before 419 CPU-h is
spent on a library that may change. The last five rows are property-cell movers: their primary rows do
not move, but their committed property records do, and the declared run refits both.

At finish, each job reports once to the row thread: the branch, the final commit, the run's last
`run.log` lines (verdict and runtime), `nproc --all` and the wall time.

Scratch: `/tmp/claude-0/x151-regen-<slug>`, `/tmp/claude-0/x151-regen-<slug>-out*`,
`/tmp/claude-0/x151-regen-<slug>.log`, `/tmp/claude-0/x151-smoke-<slug>`; delete after the row
thread confirms receipt (`git -C $CTMLE worktree remove --force $R; git -C $PLANS worktree remove --force $P; rm -rf $O $LOG`);
the checkpoints under `~/.cache/cleverly/runs` stay until the row's PR merges (`declared_run.py`).

## Part 2 runner assignments (row thread, 12-09, after the `cluster-mass-concentration` pass)

One runner thread per line; a runner with several rows runs them one after another, each under
the set-up, smoke, checkpoint and finish rules above, and reports once at the end.

| runner | rows (in order) | about |
| --- | --- | --- |
| G1 | clustered-unequal-cvtmle, few-cluster-confirm, few-cluster-floor-stacked, few-cluster-point-estimands (primary), few-cluster-arm-means-cross-fitted-ltmle, few-cluster-cross-fitted-ltmle, case-control-known-prevalence | 13 core-h |
| G2 | clustered-few-cluster-tmle (needs Docker), then learned-rule-stacked | 21 |
| G3, G4, G5 | continuous-time-longitudinal shards 1, 2, 3 (G3 merges after all three push) | 16 |
| G6, G7 | replicate-weight-tmle shards 1, 2 (G6 merges) | 53 |
| G8 | few-cluster-floor-tmle | 61 |
| G9 | few-cluster-arm-means | 64 |
| G10 | few-cluster-floor-cross-fitted-ltmle | 19 |
| G11 | few-cluster-adaptive-learners (unsharded; about 94 h wall on 4 cores; the long pole) | 376 |
| R0 to R11 | the property rerun, `property-brief.md` | 919 |

Mergers (G3, G6) fetch the other shards' outputs from their results branches
(`claude/x151-f1-regen-<slug>`; a shard pushes its `$O` under `rows/X151/fixes/F1/regen/<slug>/out-<i>/`
on the plans branch at finish) before `--merge`.
