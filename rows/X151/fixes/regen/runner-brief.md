# Runner brief: the joint X151 F1 + F5 regeneration

**Status: design-review findings B1 to B3, M1 to M8 and m1 to m6, and the confirming review's findings, fixed. Cleared
2026-12-17 for the post-release groups Q1 and Q2 only (`post-release.md`), at the `RUN` and `BR`
that `post-release.md` gives; those values override the `RUN=` line below. Every other group
still waits for the row thread.**

This brief replaces F1 Part 2 (`fixes/F1/runner-brief.md`, "Part 2", runners G1 to G11) and the
F1 property brief (`fixes/F1/property-brief.md`, R0 to R11). Both were pinned at `a8e33bfe`, which
is before F5. Every command a runner needs is in this file. `inventory.md` lists every record and
its runner, and `slugs.tsv` maps each directory to its record slug.

These are run-only jobs (Sonnet, medium effort). Do not change code, seeds, thresholds, floors,
tests or replicate counts, and do not rerun or reseed to change a result. Report once, at finish
or failure, to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`.

## Before launch (row thread)

1. **ctmle per-arm decision (settled at tmle `be3d6cce`).** The three
   `ctmle_oat_per_arm_parametric*` runners now admit `influence_curve` and `sparse_arm_plugin`; a
   shipped-curve fall back still fails the replicate. Each property row records `sparse_arm`, the
   gates read every shown interval as before, and the summary adds `sparse_arm_replicates`,
   `sparse_arm_coverage` and `supported_coverage` per cell. Labelled fits were not dropped from
   the gates: on the registered seeds the label is data-dependent (bounds_active 100%, kappa cubic
   about 92%, three_arm_shared about 50%), so dropping them would empty cells and void every
   unit's sizing and the replicate accounting. The unconditional gate is the stricter one, and the
   supported-only coverage is reported beside it. Thresholds, seeds and budgets are unchanged.
2. **Docker (settled: local).** The 15 directories with an R Docker reference (A2, D1 to D4,
   about 333 core-h) run on the local machine. Their images install R packages from CRAN, which the
   cloud blocks. Test on 2026-12-10 in a cloud container: `dockerd --registry-mirror
   https://mirror.gcr.io` started and `docker info` answered (server 29.9.3), but
   `docker build tests/canonical/drtmle` failed with "package 'remotes' is not available for this
   version of R". The set-up below still gates every Docker runner on `docker info`.
3. **Constants.** A change to any F5 constant or floor (D7, the registered study, the ATT floor
   selection) moves every row again. Pin `RUN` only once they are final for this release.
4. **Pin `RUN`.** Every tmle commit that lands before launch moves `RUN`. The row thread rewrites
   the `RUN=` line below and commits it before any runner starts. A runner never edits it.

Every row of `inventory.md` runs. No row is conditional on a replay.

## Keeping the run alive, and what a restart costs

A cloud machine restarts about 45 minutes after its session idles, and the restart kills every
process. A detached `nohup` or `setsid` process does not keep the session awake.

- Launch each command as a tracked background Bash task (`run_in_background`, timeout 7,200,000 ms)
  that runs the launcher script below. The task ends at its 2-hour limit; relaunch the same
  launcher when it does, and it resumes.
- Between launches, poll in foreground calls of at most 9 minutes (loop below). Never end the
  turn mid-run.
- Keep a `send_later` backstop of about 35 minutes that re-runs the set-up, relaunches the
  launcher if no driver process is alive and no done file exists, and re-arms itself.

**Restart cost.** A relaunch inside the same machine (the 2-hour limit) loses only the replicates
in flight, a few minutes of work, because each finished replicate is checkpointed. A machine
restart also loses `~/.cache` and `$S`: a declared or shared run resumes from the last pushed
checkpoint, losing at most the hour since it; a property shard loses its in-flight keys (up to 3
keys, the largest about 5 core-h), because their 200-replicate blocks live in `$SCRATCH`. Push
checkpoints hourly so a restart never costs more than that.

## Set-up (every job, and again after every restart)

Write the env file once per row, then start every later command with `. $ENVF`. Shell state does
not persist between tool calls, so a command that does not source it runs with empty paths.

```bash
SLUG=<row slug: the directory, or replicate_weight_tmle-s1 / -s2>; DIR=${SLUG%-s[0-9]}
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-regen-$SLUG.env
cat > $ENVF <<EOF
SLUG=$SLUG; DIR=$DIR; S=$S; ENVF=$ENVF
RUN=9029c60edcc18b29f7da62a8c22462064330eaaa   # tmle head; re-pinned only by the row thread
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
BR=claude/x151-regen-$SLUG                     # results branch, in both repositories
R=$S/x151-regen-$SLUG                          # own tmle worktree, never written before the run ends
O=$S/x151-regen-$SLUG-out                      # empty scratch --output outside the repository
LOG=$S/x151-regen-$SLUG.log; PIDF=$S/x151-regen-$SLUG.pid; DONE=$S/x151-regen-$SLUG.rc
P=$S/x151-regen-push-$SLUG; Q=rows/X151/fixes/regen/$SLUG
RSLUG=\$(awk -F'\t' -v d=$DIR '\$1==d{print \$2}' \$PLANS/rows/X151/fixes/regen/slugs.tsv)
CK=\$HOME/.cache/cleverly/runs/\$RSLUG          # this row's checkpoint directory, and nothing else
PY=/home/user/cleverly-tmle/.venv/bin/python
NEED=4                                         # cores this runner needs (runner table)
J=\$NEED                                        # --jobs of every command
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-regen-$SLUG/src:$S/x151-regen-$SLUG
EOF
. $ENVF
[ "$(nproc --all)" -ge "$NEED" ] || { echo "nproc $(nproc --all) < $NEED: stop and report"; exit 1; }
[ -x $PY ] || (cd $CTMLE && uv venv --python 3.13 && uv pip install -e ".[dev]" "scikit-learn<1.10" catboost psutil)
$PY -c "import sklearn; from packaging.version import Version as V; assert V(sklearn.__version__) < V('1.10'), sklearn.__version__"
git -C $CTMLE fetch origin
git -C $CTMLE ls-remote --exit-code --heads origin $BR >/dev/null || git -C $CTMLE push origin $RUN:refs/heads/$BR
git -C $CTMLE fetch origin $BR
git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -B x151-regen-$SLUG --track $R origin/$BR
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ "$(git -C $R rev-parse @{u})" = "$RUN" ] || { echo "not at RUN: stop and report"; exit 1; }
mkdir -p $O
```

`RUN` (9029c60e) predates the scikit-learn 1.10 port and its `pyproject.toml` does not cap
scikit-learn, so the venv must pin it. A failed assert or commit check is a stop and a report,
never an upgrade or a rebase. The results branch starts at `RUN`, so `HEAD` equals its pushed
upstream and stays pinned when `claude/project-thread-rnoq4v` moves on. A declared run also refuses
to start unless `cleverly` is imported from `$R/src`, the tree is clean, `HEAD` equals its upstream
and every thread variable is 1. Before the finish commit `$R` holds no change.

**Docker rows only.** On Linux, start the daemon by hand and gate on it:

```bash
. $ENVF
pgrep -x dockerd >/dev/null || { nohup dockerd --registry-mirror https://mirror.gcr.io > $S/dockerd.log 2>&1 & sleep 10; }
docker info >/dev/null 2>&1 || { echo "docker info failed: stop and report"; exit 1; }
```

An image that installs Python packages through the proxy builds with
`--secret id=pip_cert,src=/root/.ccr/ca-bundle.crt`; the R images do not use it. On the local
machine Docker Desktop runs the daemon, and the `docker info` gate is the same. If an image build
fails, stop and report: do not drop the reference.

**Smoke first** (about a minute, never into the repository):
`. $ENVF; cd $R; $PY -m tests.canonical.$DIR.regenerate --replicates 2 --output $S/x151-smoke-$SLUG --jobs $J`,
with the row's `--skip-reference` flag where its command has it. `few-cluster-confirm` has no
`regenerate` driver and no record slug (`RSLUG` is empty): skip its smoke, and never run a
checkpoint push or restore for it (the guards below check `RSLUG`).

## Commands

Each row has one launcher. Write it once, then start it as the tracked background task:

```bash
. $ENVF
cat > $S/x151-regen-$SLUG.run.sh <<EOF
#!/bin/bash
. $ENVF; cd \$R; echo \$\$ > \$PIDF; rm -f \$DONE
<command from the table> >> \$LOG 2>&1
echo \$? > \$DONE
EOF
chmod +x $S/x151-regen-$SLUG.run.sh
# then: Bash run_in_background, timeout 7200000: $S/x151-regen-$SLUG.run.sh
```

Before any relaunch, check that no driver of the row is alive
(`pgrep -f "tests.canonical.$DIR.regenerate"`, which only reads; never `pkill -f`; on the local
machine see its section). A second
driver on the same key refuses anyway (`host_lock`).

`J` is set in `$ENVF` (`J=$NEED`).

| form (`inventory.md`) | command |
| --- | --- |
| declared | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J` |
| declared, Docker reference | the same; the driver builds the image from `tests/canonical/<reference>` on first use, and rows that share an image build it once |
| shared, `--skip-reference` | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J --skip-reference` |
| shared, no reference, or Docker reference | `$PY -u -m tests.canonical.$DIR.regenerate --output $O --jobs $J` |
| `replicate_weight_tmle` (C3 runs `SLUG=replicate_weight_tmle-s1`, C4 runs `-s2`) | the declared command plus `--shard 1/2` or `--shard 2/2`. Each pushes its partial `O` hourly to `$Q/out-wip/` (push block) and its finished `O` to `rows/X151/fixes/regen/$SLUG/out/` on its own plans results branch. C4 then fetches both branches and runs `$PY -m tests.canonical.replicate_weight_tmle.regenerate --output $S/x151-regen-replicate_weight_tmle-merged --merge <s1 out> <s2 out>`, finishing on its own tmle branch `claude/x151-regen-replicate_weight_tmle-s2` |
| `continuous_time_longitudinal` (F) | shards 1/3, 2/3 and 3/3 one after another, each with `--shard i/3` and `O=$S/x151-regen-$SLUG-out-$i`; then `--output $S/x151-regen-$SLUG-merged --merge <O1> <O2> <O3>` |
| `learned_rule_stacked` (F) | `$PY -u -m tests.canonical.learned_rule_stacked.regenerate --jobs 4 --output $O` (RM30 run form) |
| `few-cluster-confirm` (F) | `$PY -m tests.studies.few_cluster_confirm run --output $O --jobs $J`, then `... summarize --output $O`; push the summary files, not `rows-0.csv.gz`, to `rows/X151/fixes/regen/few-cluster-confirm/`. It does not resume |
| property rerun (P0 to P11) | "Property runners" below |

A `--skip-reference` row whose driver refuses the flag at run time stops before it fits. Report
the refusal and do not drop the flag.

**Polling** (foreground, at most 9 minutes per call, for the whole run):

```bash
. $ENVF; for k in 1 2; do
  kill -0 "$(cat $PIDF 2>/dev/null)" 2>/dev/null || break
  sleep 240; echo "$(date +%H:%M) $SLUG | $(tail -n 1 $LOG | cut -c1-140)"; done
if [ -f $DONE ]; then echo "finished rc=$(cat $DONE)"; tail -n 20 $LOG
elif ! kill -0 "$(cat $PIDF 2>/dev/null)" 2>/dev/null; then echo "stopped without a done file: relaunch"; fi
```

The row is finished only when `$DONE` exists. A dead launcher without it (the 2-hour limit, a
kill, a restart) means relaunch, not finish.

## Checkpoints, resume, finish

**Push checkpoints** hourly, through a plans worktree on the results branch, so `$R` stays clean.
Copy only this row's checkpoint directory `$CK`, never the whole cache, which other rows on the
same machine share:

```bash
. $ENVF
git -C $PLANS worktree prune
[ -d $P ] || { git -C $PLANS fetch origin; git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null \
  && git -C $PLANS worktree add -B $BR $P origin/$BR || git -C $PLANS worktree add -B $BR $P origin/claude/project-thread-rnoq4v; }
if [ -n "$RSLUG" ] && [ -d "$CK" ]; then
  mkdir -p $P/$Q/runs && tar -C $CK --exclude=_lock -cf - . | tar -C $P/$Q/runs -xf -   # never the lock
fi
case $SLUG in replicate_weight_tmle-s*|continuous_time_longitudinal)   # shards resume from their own O
  mkdir -p $P/$Q/out-wip && cp -r $S/x151-regen-$SLUG-out*/ $P/$Q/out-wip/ 2>/dev/null ;; esac
cp $LOG $P/$Q/
cd $P && git add -f $Q && { git diff --cached --quiet || git commit -q -m "X151 regen $SLUG: checkpoint"; }
for t in 1 2 3 4; do git push -q origin HEAD:$BR && break
  sleep $((t*15)); git fetch -q origin $BR && git rebase -q origin/$BR; done
```

Only this runner writes `$BR`, so a rebase can only meet its own earlier push. If all four
attempts fail, or a push fails on size or `commit_refs`, push the files through the REST git data
API (`git/blobs`, `git/trees`, `git/commits`, then `-X PATCH git/refs/heads/$BR`) and report it.

**Resume after a restart.** Rerun the set-up, recreate the plans worktree `$P` (the first three
lines of the push block: `worktree prune`, then `worktree add`, which checks out the last pushed
checkpoint), then restore:

```bash
. $ENVF
if [ -n "$RSLUG" ] && [ -d $P/$Q/runs ]; then
  mkdir -p $CK && cp -rn $P/$Q/runs/. $CK/ && rm -f $CK/*/_lock   # a lock from the dead machine refuses
fi
case $SLUG in replicate_weight_tmle-s*|continuous_time_longitudinal)
  [ -d $P/$Q/out-wip ] && cp -rn $P/$Q/out-wip/. $S/ ;; esac      # each shard O back to its own path
```

Then relaunch the launcher. A non-shard row reuses its checkpoints and may keep the same `O` (the
set-up recreates it empty). A shard row resumes only into the same `--output` it started with
(`shard.json`), so it keeps that `O` and its path; never point a shard at a new `O`. `run.log`
records what was reused. Never pass `--fresh`.

**Finish, declared form.** The artifacts are in `$R/tests/canonical/$DIR/`.
**Finish, shared form.** Copy them first: `cp -r $O/. $R/tests/canonical/$DIR/`.
Then, for both forms:
`. $ENVF; git -C $R add -A tests/canonical/$DIR && git -C $R commit -m "Regenerate $SLUG at $RUN (X151 F1+F5)" && git -C $R push origin HEAD:$BR`.
A shard pushes its `O` under `$Q/out/` on its plans results branch instead, and the merging runner
fetches it from there.

**A red verdict or a failed gate.** Commit and push the artifacts exactly as produced, with the
same finish commands, and report the failing rows, cells and values. Do not rerun, reseed, or
change anything. The row thread decides. If the driver exits non-zero with no artifacts, push the
log and the checkpoints and report.

**Report** (once per runner, at the end): each row's branch and final commit, its verdict as
`run.log` states it, the last `run.log` lines, `nproc --all`, and the wall time.

**Scratch.** Delete it after the row thread confirms receipt, or 24 hours after the report if no
confirmation comes (everything is pushed by then):
`. $ENVF; git -C $CTMLE worktree remove --force $R; git -C $PLANS worktree remove --force $P; rm -rf $S/x151-regen-$SLUG-out* $S/x151-smoke-$SLUG $LOG $PIDF $DONE $S/x151-regen-$SLUG.run.sh $ENVF`.
The checkpoints under `$CK` stay until the row's PR merges (`declared_run.py`); they are pushed.

## Property runners (P0 to P11)

Every draw key of `few_cluster_point_estimands` (736 keys) at 8,000 draws on the `property`
stream, 96 shards packed by `pilot_costs`. Runner `Pi` takes shards `8i` to `8i+7`. The committed
`property-timing.csv` sums to 919 CPU-h. The largest key peaks at 5.2 GB, so run
`P_PROCS = min(nproc, floor(GB / 5))` shards at a time: 3 on a 4-core, 16 GB machine.

**Set-up** (every launch and after every restart):

```bash
I=<runner number 0..11>; S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-prop-$I.env
cat > $ENVF <<EOF
I=$I; S=$S; ENVF=$ENVF
RUN=9029c60edcc18b29f7da62a8c22462064330eaaa   # the same RUN line as above
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
BR=claude/x151-regen-property-P$I              # results branch, in both repositories
L=$S/x151-prop-lib-$I; P=$S/x151-prop-push-$I
OUT=$S/x151-prop-push-$I/rows/X151/fixes/regen/property
SCRATCH=$S/x151-prop-scratch-$I; LOGS=$S/x151-prop-logs-$I
PIDF=$S/x151-prop-$I.pid; DONE=$S/x151-prop-$I.rc; P_PROCS=3
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-prop-lib-$I/src:$S/x151-prop-lib-$I OUT SCRATCH
EOF
. $ENVF
[ "$(nproc --all)" -ge 4 ] && [ "$(free -g | awk '/Mem:/{print $2}')" -ge 15 ] || { echo "machine too small: stop and report"; exit 1; }
[ -x $PY ] || (cd $CTMLE && uv venv --python 3.13 && uv pip install -e ".[dev]" "scikit-learn<1.10" catboost psutil)
$PY -c "import sklearn; from packaging.version import Version as V; assert V(sklearn.__version__) < V('1.10'), sklearn.__version__"
git -C $CTMLE fetch origin
git -C $CTMLE ls-remote --exit-code --heads origin $BR >/dev/null || git -C $CTMLE push origin $RUN:refs/heads/$BR
git -C $CTMLE fetch origin $BR
git -C $CTMLE worktree prune; git -C $PLANS worktree prune
[ -d $L ] || git -C $CTMLE worktree add -B x151-regen-property-P$I --track $L origin/$BR
[ "$(git -C $L rev-parse HEAD)" = "$RUN" ] && [ "$(git -C $L rev-parse @{u})" = "$RUN" ] || { echo "not at RUN: stop and report"; exit 1; }
git -C $PLANS fetch origin
[ -d $P ] || { git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null \
  && git -C $PLANS worktree add -B $BR $P origin/$BR || git -C $PLANS worktree add -B $BR $P origin/claude/project-thread-rnoq4v; }
mkdir -p $OUT $SCRATCH $LOGS
```

The tmle results branch is never written; it only pins the library at `RUN`.

**Launcher** (tracked background task, timeout 7,200,000 ms, relaunched when it ends):

```bash
. $ENVF
cat > $S/x151-prop-$I.run.sh <<EOF
#!/bin/bash
. $ENVF; cd \$L; echo \$\$ > \$PIDF; rm -f \$DONE
seq \$((8*I)) \$((8*I+7)) | xargs -P "\$P_PROCS" -I{} sh -c \
  "\$PY -m tests.studies.few_cluster_point_estimands --stream property --replicates 8000 --shard {} --shards 96 --output \"\$OUT\" --scratch \"\$SCRATCH\" >> \$LOGS/shard-{}.log 2>&1"
echo \$? > \$DONE
EOF
chmod +x $S/x151-prop-$I.run.sh
```

Poll with the loop above, using `$PIDF`, `$DONE` and `tail -n 1 $LOGS/shard-*.log`. A finished
key is `$OUT/<law>__<option>__j<J>/` holding a `done` file. A shard skips finished keys, and an
in-flight key resumes from its last 200-replicate block in `$SCRATCH/<key>.chunks/`.

**Checkpoints:** hourly and at the end, with the same four-attempt push loop:
`. $ENVF; cd $P && git add -f rows/X151/fixes/regen/property && { git diff --cached --quiet || git commit -q -m "X151 regen property P$I: checkpoint"; }`,
then the push loop with `$BR`. After a restart, rerun the set-up and relaunch; the finished keys
are already in `$P`.

**Done when** `$DONE` exists, every key of the runner's shards has a `done` file, and no shard log
ends in a traceback:
`. $ENVF; cd $L; $PY -c "import os; from tests.studies import few_cluster_point_estimands as s; m=[s.key_label(k) for i in range(8*$I, 8*$I+8) for k in s.pack(s.pilot_costs(), 96)[i] if not os.path.exists(os.path.join(os.environ['OUT'], s.key_label(k), 'done'))]; print('missing', m)"`.

**If something fails:** a traceback reruns that shard once (it resumes); if it fails again, push
what is done and report. Out of memory: lower `P_PROCS` by one in `$ENVF` and relaunch. Full disk:
delete `$SCRATCH` entries only for keys with a `done` file, then relaunch.

**Report:** branch and final commit, wall time, `nproc --all`, the sum of `cpu_seconds` over the
runner's `key.csv` files, the count of keys with `lost > 0`, and `du -sh $OUT`.

**Scratch** (after confirmation, or 24 hours after the report):
`. $ENVF; git -C $CTMLE worktree remove --force $L; git -C $PLANS worktree remove --force $P; rm -rf $SCRATCH $LOGS $PIDF $DONE $S/x151-prop-$I.run.sh $ENVF`.

## The local machine (runners L-A2, L-D1 to L-D4, L-A1)

These run through the local Remote Control thread, one row at a time (the machine takes one heavy
job at a time). Use the cloud commands with these changes: `S=$HOME/x151-regen` (Git Bash and
Windows Python see different `/tmp` directories), the local clones for `CTMLE` and `PLANS`,
`PY=$R/.venv/Scripts/python.exe` built in the worktree with `uv venv --python 3.13 && uv pip
install -e ".[dev]" "scikit-learn<1.10" catboost psutil` (check `cleverly.__file__` is under
`$R/src`), `NEED=16` (so `J=16`), `CK=$(cygpath -u "$LOCALAPPDATA")/cleverly/runs/$RSLUG` (the
drivers' `runs_root()` uses `%LOCALAPPDATA%` on Windows; write `CK` with `\$RSLUG` escaped, as
above), and Docker Desktop instead of `dockerd`. Git Bash's `pgrep` cannot see Windows Python
processes: check the launcher with `kill -0 "$(cat $PIDF)"` (it is a Git Bash process), and look
for a live driver with
`powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ? CommandLine -match 'tests.canonical.$DIR.regenerate' | select ProcessId"`. The clone uses `autocrlf=true`:
run `git ls-files --eol tests/canonical/$DIR` before the finish commit and report any `crlf` line
in a hashed artifact instead of committing it. The keepalive and backstop rules do not apply; the
local machine does not restart on idle.

## Runner assignments

Core-hours come from the committed runs, except where `inventory.md` says measured or estimated.
Cloud wall times assume a 4-core, 16 GB runner; local ones the 16-core machine. A runner with
several rows runs them in the order listed and reports once.

| runner | rows (in order) | core-h | cores | Docker | wall |
| --- | --- | --- | --- | --- | --- |
| P0 to P11 | property rerun of `few_cluster_point_estimands`, shards `8i` to `8i+7` | 919 (about 77 each) | 4 (16 GB) | no | about 26 h each |
| A3 | `omitted_variable_bound_plugin` | about 25 (measured rate) | 4 | no | about 7 h |
| C1 | `few_cluster_arm_means` | 64 | 4 | no | 16 h |
| C2 | `few_cluster_floor_tmle` | 61 | 4 | no | 15 h |
| C3 | `replicate_weight_tmle-s1`, `refuter_calibration_point` | 65 | 4 | no | 16 h |
| C4 | `replicate_weight_tmle-s2`, then the merge; `riesz_point`, `riesz_weak_overlap` | 49 | 4 | no | 12.5 h |
| S1 | 15 of the 16 `--skip-reference` rows, then `omitted_variable_bound`, `cvtmle_fold`, `multi_arm_ctmle_selector`, `default_bands`, `lmtp_clustered_ltmle` (`--skip-reference`) | 41.5 | 4 | no | 10.5 h |
| S2 | `stratified_drtmle_foldwise`, `small_sample_wald`, `marginal_bound_limit_coverage`, `drtmle_foldwise`, `band_t_reference`, `drtmle_foldwise_n1500` | 56 | 4 | no | 14 h |
| S3 | the 27 small declared rows of `inventory.md` (runner S3), then the three `ctmle_oat_per_arm_parametric*` rows | 40 | 4 | no | 10 h |
| F | `continuous_time_longitudinal` (3 shards, then the merge), `few_cluster_floor_ltmle`, `learned_rule_stacked`, `few_cluster_arm_means_ltmle`, `few_cluster_crossfit_ltmle`, `few-cluster-confirm` | 51 | 4 | no | 13 h |
| L-A2 | `adaptive_iptw_pairing` (drtmle image) | 154 | 16 (local) | yes | about 10 h |
| L-D1 | `drtmle_stratified`, `drtmle_mar_multi_arm` (drtmle image) | 77 | 16 (local) | yes | about 5 h |
| L-D2 | `adaptive_iptw`, `drtmle_composite`, `drtmle_oat_per_arm_strata_missing`, `drtmle`, `drtmle_oat_per_arm`, `multi_arm_drtmle` (drtmle image) | 35 | 16 (local) | yes | about 2.5 h |
| L-D3 | `two_phase_tmle` (txshift image), `ltmle_few_cluster` (ltmle image) | 55 | 16 (local) | yes | about 3.5 h |
| L-D4 | `tmle_mar_attributable`, `tmle_mar_arm_indexed_cvtmle`, `ctmle_derivative`, `ctmle_sequences` (four images) | 12 | 16 (local) | yes | about 1 h, plus image builds |
| L-A1 | `few_cluster_adaptive_learners` (unsharded; its driver offers no shard) | 376 | 16 (local) | no | about 23.5 h |

**Total:** about 2,081 core-h. Cloud: 21 runners, 1,372 core-h, each within 26 h. Local: one
queue of six runners, 709 core-h, about 46 h in series (Docker rows first, then L-A1). If the
local machine is busy, L-A1 can run on a 4-core cloud runner instead (about 94 h, resumed across
restarts from pushed checkpoints).

## After the runners (row thread)

1. **Property merge and combine.** Create the tmle branch `claude/x151-regen-property-combined`
   at `RUN`. Merge the twelve plans branches `claude/x151-regen-property-P0` to `-P11` into one
   property directory, then in a worktree of the new branch run
   `$PY -m tests.studies.few_cluster_point_estimands --combine --output <merged property dir>`. It
   writes the combined record into `tests/canonical/few_cluster_point_estimands/`. Commit it as
   `Combine few_cluster_point_estimands property record at <RUN> (X151 F1+F5)` and push the
   branch.
2. **Primary.** The `few_cluster_point_estimands` declared primary (under 0.1 core-h) runs from
   the head of `claude/x151-regen-property-combined` (its `HEAD` equals its upstream), because it
   reuses the committed property summary. Commit it on the same branch.
3. **Collect.** Cherry-pick each results branch's artifact commit (and the two commits of step 1
   and 2) onto `claude/project-thread-rnoq4v`, and remove the `continuous_time_longitudinal` row of
   `tests/canonical/reruns-pending.md` in the same change.
4. **Asymmetric screen refresh.** The screen recomputes a study's row from its committed records,
   and `test_the_screen_lists_every_registered_study_once` and the refit-record check read it.
   For every record slug in `slugs.tsv` that is not already in `CURRENT`, add an entry to
   `CURRENT` in `tests/studies/evidence/asymmetric_audit.py` reading
   `"regenerated under the shipped intervals (X151 F1+F5 regen at <RUN[:8]>)"`, and remove the
   slug from `REGENERATE` and `SCREEN_REASONS` if it is there. Keep the existing reasons of slugs
   already in `CURRENT`. The refit directories under `tests/canonical/asymmetric-refit/` stay;
   the check skips a `CURRENT` study. Then run
   `$PY -m tests.studies.evidence.asymmetric_audit $(tail -n +2 $PLANS/rows/X151/fixes/regen/slugs.tsv | cut -f2) --jobs 4`
   and `$PY -m pytest -q tests/unit/test_asymmetric_audit.py`, and commit
   `tests/canonical/asymmetric-audit-screen.csv` with the `CURRENT` change.
5. **Evidence pages and checks.** Regenerate the method-evidence pages with
   `$PY -m tests.studies.evidence.document`, then run the fast suite's verdict tests.

## Local rows on Windows: the map-release wrapper (2026-12-11)

L-A2 failed at its last step (`write_spooled_rows`, `PermissionError` WinError 32 on
`.columns-*/11.arrow`): at RUN a column file stays memory-mapped when its scratch folder closes.
Main fixed it in cleverly-tmle 9391a58e (#1087), result-neutral, but a commit on RUN would change
the resume key and refuse every checkpoint. So every local row runs its driver through
`rows/X151/fixes/regen/windows_map_release.py` (this branch), which applies main's fix in memory
from outside the tree. It writes the same bytes (checked on a spooled frame: identical parquet
sha256), so `RUN`, the clean tree and the key are unchanged.

- **L-A2 rerun.** Keep the worktree, venv and run scratch (`d4b3bda2e8f5`, 24,000 checkpointed
  groups). Confirm `git rev-parse HEAD` is RUN and `git status --porcelain` prints nothing
  (restore `tests/canonical/adaptive_iptw_pairing` with `git checkout --` and `git clean -fd` if
  the failed run left files). With an **empty new** output folder, same thread variables, Docker
  running:

  ```bash
  $PY -u $PLANS/rows/X151/fixes/regen/windows_map_release.py tests.canonical.adaptive_iptw_pairing.regenerate --output $O2 --jobs $J
  ```

  It must reuse the checkpointed fits (minutes, not hours). If it starts fitting from scratch,
  stop and report.
- **L-D1 to L-D4 and L-A1.** Use the same form from the start: replace
  `$PY -u -m tests.canonical.$DIR.regenerate` with
  `$PY -u $PLANS/rows/X151/fixes/regen/windows_map_release.py tests.canonical.$DIR.regenerate`,
  every other argument unchanged.
- In each report, say the row used the wrapper. Finish, failure and cleanup rules as above.
