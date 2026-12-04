# X132 declared-run runner brief (2026-12-04, rev 2)

**Rev 2.** The rev 1 run at `2460157251` finished shards 1 to 3, but every primary fit of shard 4
raised (`TMLEResult` has no `initial_estimates`; fixed at `99051d3816`, with a one-key test, plus
the module list at `9ae9e6bcd5`). The run key includes the commit, so all four shards rerun at
`9ae9e6bcd5` into new directories and onto new branches (`claude/x132-run2`,
`claude/x132-run2-ckpt`). Leave `claude/x132-run`, `claude/x132-run-ckpt` and any old
`/tmp/x132-run*` and `/tmp/x132-ckpt` alone; do not reuse their checkpoints. `claude/x132-run2`
already exists on origin at the commit, so every runner checks it out. If the container has no
`.venv`, create it with `uv sync --extra dev --extra study` (changes no repo file).

The declared run of `inverse-weight-calibration` (plan rev 13.3, section 5.3), through
`tests/canonical/inverse_weight_calibration/regenerate.py`, the sharded declared-run form
(`tests/canonical/sharded_run.py`). Mechanical; no design judgment. The design test already holds
the declaration (`tests/unit/test_inverse_weight_calibration_design.py`).

**Commit:** `9ae9e6bcd5` (on `claude/project-thread-nzzhpp`). **Branches:** the run creates
`claude/x132-run2` (the run and its results) and `claude/x132-run2-ckpt` (checkpoint tarballs only).
Never force-push or reset an existing remote branch. Runners may commit and push results to
`claude/x132-run2`, and checkpoints to `claude/x132-run2-ckpt`; open no PR.

**Report to:** the row thread "Deliver roadmap row X132". **Never** change code, thresholds,
seeds, laws or tests, and never rerun anything to change a result. A traceback, a refusal, or a red
cell stops nothing that has already been decided: report it to the row thread with the log tail,
do not patch, do not rerun. A gated study whose verdict fails still publishes its run (the merge
copies the artifacts, then exits with the driver's error): commit and push it as below and report.

## Placement and work

Cloud, Python only (no R, no container). **Four shards on four runners, 4 vCPU each**, run in
parallel; the runner of shard 4 also does the merge and the finish.

- Work: about 9.0 CPU-hours in all (plan 5.3): L0_oracle 16,000 keys, LC_oracle 40,000,
  LW_oracle 3,200, L0_logit 2,000, L1_logit 1,000, L2_logit 1,000, LH_logit 1,000, L0_flex (the
  default library, about 39 s a key) 300, large (n = 10^5, three fits a key) 5,000, L1_large (the
  statistic alone at n = 10^5) 40,000, and the primary phase's 1,000 fits (shard 4 only).
- A shard is the `i`-th contiguous block of every group, so each carries a quarter of every
  group: about 2.25 CPU-hours, **about 40 to 60 minutes wall on 4 cores** (P0's cloud timings
  ran about 1.4 times this session's), plus setup and pushes. Shard 4 adds the primary phase
  (a few minutes).
- Keys and checkpoint files per shard: shards 1 to 3 hold 27,375 each; shard 4 holds 28,375
  (27,375 property keys plus 1,000 primary). The run has 110,500 in all.

**Sizes.** Measured on 2,790 smoke rows (the shared writer, zstd): `property-replicates.parquet`
holds 360,100 rows and should be about 15 to 35 MB; every other artifact is small. The writer
rewrites a file over 90 MB in a compact form and splits it into numbered parts if still larger, so
no committed file can exceed GitHub's 100 MB limit. Each key's checkpoint is about 1 KB, so a
shard's tarball is about 25 to 40 MB. If one exceeds 90 MB, split it (`split -b 90m` into
`shard-$I.tgz.part-aa`, `-ab`, ...) and restore with `cat ... | tar xz`; report that you did.

**The run guard** (refuses before fitting): a clean tree, `HEAD` equal to its pushed upstream,
`cleverly` imported from this tree's `src`, and every thread variable (`OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS`) equal
to 1. So never commit into the running tree: checkpoints go through a second worktree. All four
shards must run at the same commit; the merge refuses otherwise.

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block below
starts with its own variables line; run each block in one call. Set `I` to the runner's shard
(1, 2, 3 or 4).

## Setup (each runner)

The first runner to start creates `claude/x132-run2`; the others check it out.

```bash
cd /home/user/cleverly-tmle
git fetch origin
if git ls-remote --exit-code origin claude/x132-run2 >/dev/null; then
  git checkout -B claude/x132-run2 origin/claude/x132-run2
else
  git checkout -B claude/x132-run2 9ae9e6bcd5d43f18d973d473dbf99d8adbc568a3
  git push -u origin claude/x132-run2
fi
git branch --set-upstream-to=origin/claude/x132-run2
test "$(git rev-parse HEAD)" = "9ae9e6bcd5d43f18d973d473dbf99d8adbc568a3" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132-run2      # outside the repo
```

## Run one shard

```bash
cd /home/user/cleverly-tmle
I=1
O=/tmp/x132-run2/shard-$I; R=tests.canonical.inverse_weight_calibration.regenerate; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
nohup .venv/bin/python -m $R --output $O --jobs $J --shard $I/4 >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

The first stdout line reads `shard $I/4: 27375 keys into /tmp/x132-run2/shard-$I` (28375 for shard
4). The shard is done when the process has exited and stdout's last line reads
`shard $I/4 wrote /tmp/x132-run2/shard-$I; complete: True`, and `$O/shard.json` has
`"complete": true`. `complete: False`, or a traceback, stops the runner: report it.

**Keepalive.** Cloud machines restart when a session sits idle. Keep the session active for the
whole run with foreground sleep-and-check polling every 3 to 5 minutes; never end the turn
mid-run. Each check prints one line (the run writes no per-key log line; progress is the count of
checkpoint files against the shard's 27,375 or 28,375):

```bash
I=1; O=/tmp/x132-run2/shard-$I
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; find $O/checkpoints -type f -name '*.pkl.gz' | wc -l; tail -1 $O.stdout.log
```

## Checkpoints, pushes and resume

- Each finished key is one file under `$O/checkpoints/`, written atomically.
- At least every 30 minutes and when the shard finishes, push one tarball of the shard's output
  (`checkpoints`, `shard.json`, `run.log`) and its stdout log to `claude/x132-run2-ckpt` from a
  second worktree (never commit into the running tree). The first push creates the branch from the
  run branch; every later push and restore builds on `origin/claude/x132-run2-ckpt` and never
  resets it. Shards push to their own file, so concurrent pushes only need a rebase:

  ```bash
  cd /home/user/cleverly-tmle
  I=1; O=/tmp/x132-run2/shard-$I; C=/tmp/x132-ckpt2
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-run2-ckpt >/dev/null; then
      git fetch origin claude/x132-run2-ckpt
      git worktree add $C -B claude/x132-run2-ckpt origin/claude/x132-run2-ckpt
    else
      git worktree add --no-track $C -B claude/x132-run2-ckpt origin/claude/x132-run2
    fi
  fi
  mkdir -p $C/run
  tar czf $C/run/shard-$I.tgz --exclude='*.tmp' --warning=no-file-changed --warning=no-file-removed -C /tmp/x132-run2 shard-$I shard-$I.stdout.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f run/shard-$I.tgz && git commit -qm "X132 run shard $I/4 checkpoint $(find $O/checkpoints -type f | wc -l) keys" \
    && { git push -q origin claude/x132-run2-ckpt || { git pull -q --rebase origin claude/x132-run2-ckpt && git push -q origin claude/x132-run2-ckpt; }; }
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"),
  push the tarball through the REST git data API (guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  I=1; C=/tmp/x132-ckpt2
  git worktree prune
  git fetch origin claude/x132-run2-ckpt
  git worktree add $C -B claude/x132-run2-ckpt origin/claude/x132-run2-ckpt
  mkdir -p /tmp/x132-run2 && tar xzf $C/run/shard-$I.tgz -C /tmp/x132-run2 && find /tmp/x132-run2/shard-$I/checkpoints -type f | wc -l
  ```

  Then check `git status -s` prints nothing and `HEAD` is the commit above, and run the Run block
  again into the same `$O`. It resumes from the finished keys (`shard.json` records each
  invocation). Never pass `--fresh` to a shard that holds finished keys.

## Merge and finish (shard 4's runner, after all four shards are complete)

Wait until each of shards 1 to 3 has pushed its final tarball (its commit message reads
`... checkpoint 27375 keys`, and its runner has posted `complete: True` to the row thread). Then
restore all four into `/tmp/x132-run2` and merge:

```bash
cd /home/user/cleverly-tmle
C=/tmp/x132-ckpt2; R=tests.canonical.inverse_weight_calibration.regenerate; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
cd $C && git pull -q origin claude/x132-run2-ckpt && cd /home/user/cleverly-tmle
for i in 1 2 3; do tar xzf $C/run/shard-$i.tgz -C /tmp/x132-run2; done
for i in 1 2 3 4; do grep -q '"complete": true' /tmp/x132-run2/shard-$i/shard.json || { echo "shard $i incomplete: stop"; exit 1; }; done
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
.venv/bin/python -m $R --output /tmp/x132-run2/merged --jobs $J \
  --merge /tmp/x132-run2/shard-1 /tmp/x132-run2/shard-2 /tmp/x132-run2/shard-3 /tmp/x132-run2/shard-4 \
  2>&1 | tee /tmp/x132-run2/merge.stdout.log
```

The merge refuses unless every shard is complete, ran at this commit under this run's key, and
the four hold all 110,500 keys once. It fits nothing: it joins the checkpoints, writes the
artifacts, the manifest and `run.log` into `/tmp/x132-run2/merged`, and copies them into
`tests/canonical/inverse_weight_calibration/`. It exits non-zero if a gated cell is red, after the
copy.

**Finish in the main tree** (on `claude/x132-run2`; nothing else is running): commit everything
the declared run wrote into the study directory, and nothing else:

```bash
cd /home/user/cleverly-tmle
git status -s                       # only paths under tests/canonical/inverse_weight_calibration/
git add tests/canonical/inverse_weight_calibration
git commit -m "X132 declared run of inverse-weight-calibration at 9ae9e6bcd5"
git push origin claude/x132-run2
```

That is: `replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`,
`property-replicates.parquet` (or its numbered compact parts, if the writer split it),
`properties.csv`, `gates.csv`, `manifest.json`, `run.log`, and the property-failure files
(`property-failures.*`, accounting, witnesses) only if any fit failed. If `git status` shows a
path outside that directory, stop and report. Do not edit any file, do not open a PR.

Report to the row thread: the results commit, the merge's last stdout lines, `gates.csv` (each
cell's count, rate, bound and verdict), and each shard's `seconds` from `shard.json`.
