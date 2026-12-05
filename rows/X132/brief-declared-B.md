# X132 Part B declared-run runner brief (2026-12-05, rev 1)

The declared run of `inverse-weight-calibration-longitudinal` (`declared-B.md` rev 2, cleared by
`study-review-declared-B-2.md`, "run as is"), through
`tests/canonical/inverse_weight_calibration_longitudinal/regenerate.py`, the sharded declared-run
form (`tests/canonical/sharded_run.py`). Mechanical; no design judgment. The design test holds the
declaration (`tests/unit/test_inverse_weight_calibration_longitudinal_design.py`). If the
container has no `.venv`, create it with `uv sync --extra dev --extra study` (changes no repo
file).

**Commit:** `07893b522a` (on `claude/project-thread-nzzhpp`). **Branches:** the run creates
`claude/x132-partb-run` (the run and its results) and `claude/x132-partb-run-ckpt` (checkpoint
tarballs only). Never force-push or reset an existing remote branch. Runners may commit and push
results to `claude/x132-partb-run`, and checkpoints to `claude/x132-partb-run-ckpt`; open no PR.

**Report to:** the row thread "Deliver roadmap row X132". **Never** change code, thresholds,
seeds, laws or tests, and never rerun anything to change a result. A traceback, a refusal, or a
red cell stops nothing that has already been decided: report it to the row thread with the log
tail, do not patch, do not rerun. A gated study whose verdict fails still publishes its run (the
merge copies the artifacts, then exits with the driver's error): commit and push it as below and
report.

**Scratch:** `/tmp/x132b-run`, `/tmp/x132b-ckpt` (the checkpoint worktree). Delete both at the end
of the job, after the final pushes (`git worktree remove --force /tmp/x132b-ckpt; rm -rf
/tmp/x132b-run`). Never write to `/mnt/project-files`.

## Placement and work

Cloud, Python only (no R, no container). **Six shards on six runners, 4 vCPU each**, run in
parallel; the runner of shard 6 also does the merge and the finish.

- Work: about 120 CPU-hours in all (`declared-B.md` section 4, per-key times from a smoke under
  contention; expect 80 to 120). Groups and keys: O-LB0 3,600, O-LB3 3,600, O-LB5 7,200, O-LB6
  3,600, O-LB3s 1,000, O-LBC 14,400, O-LB5c 3,600, O-IPSI 7,200, T-LB0 34,000, T-LB3 30,000,
  F-LB0 1,000, D-LB1 1,000, D-LB1-4000 1,000, D-LB4 1,000, D-LB5 1,000, F-LB5c 1,000, F-IPSI
  1,000, D-IPSI 2,400, B-LB0 2,000, B-LB3 2,000, B-F-LB0 1,000, B-LB1 1,000, B-LBC 400 (the
  balance groups are about 40 s a key and half the work), and the primary phase's 1,000 fits
  (shard 6 only).
- A shard is the `i`-th contiguous block of every group, so each carries a sixth of every group:
  about 20 CPU-hours, **about 5 to 8 hours wall on 4 cores**, plus setup and pushes.
- Keys and checkpoint files per shard: 1: 20,672; 2: 20,670; 3: 20,658; 4: 20,672; 5: 20,670;
  6: 21,658 (20,658 property keys plus 1,000 primary). The run has 125,000 in all.

**Sizes.** Each key's checkpoint is about 1 KB, so a shard's tarball is about 20 to 30 MB. The
shared writer rewrites any artifact over 90 MB in a compact form and splits it into numbered
parts if still larger, so no committed file can exceed GitHub's 100 MB limit. If a tarball
exceeds 90 MB, split it (`split -b 90m` into `shard-$I.tgz.part-aa`, `-ab`, ...) and restore with
`cat ... | tar xz`; report that you did.

**The run guard** (refuses before fitting): a clean tree, `HEAD` equal to its pushed upstream,
`cleverly` imported from this tree's `src`, and every thread variable (`OMP_NUM_THREADS`,
`OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS`) equal
to 1. So never commit into the running tree: checkpoints go through a second worktree. All six
shards must run at the same commit; the merge refuses otherwise.

## Shell variables

Environment variables do not survive from one Bash call to the next (`cd` does). Every block below
starts with its own variables line; run each block in one call. Set `I` to the runner's shard
(1 to 6).

## Setup (each runner)

The first runner to start creates `claude/x132-partb-run`; the others check it out.

```bash
cd /home/user/cleverly-tmle
git fetch origin
if git ls-remote --exit-code origin claude/x132-partb-run >/dev/null; then
  git checkout -B claude/x132-partb-run origin/claude/x132-partb-run
else
  git checkout -B claude/x132-partb-run 07893b522ad40bae27940262d6cdd634cf90eb9c
  git push -u origin claude/x132-partb-run
fi
git branch --set-upstream-to=origin/claude/x132-partb-run
test "$(git rev-parse HEAD)" = "07893b522ad40bae27940262d6cdd634cf90eb9c" || { echo "wrong commit: stop"; exit 1; }
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
mkdir -p /tmp/x132b-run      # outside the repo
```

## Run one shard

```bash
cd /home/user/cleverly-tmle
I=1
O=/tmp/x132b-run/shard-$I; R=tests.canonical.inverse_weight_calibration_longitudinal.regenerate; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
nohup .venv/bin/python -m $R --output $O --jobs $J --shard $I/6 >> $O.stdout.log 2>&1 &
echo $! > $O.pid
```

The first stdout line reads `shard $I/6: <keys> keys into /tmp/x132b-run/shard-$I`, with the shard's count from the table above. The shard is done when the process has exited and stdout's last line reads
`shard $I/6 wrote /tmp/x132b-run/shard-$I; complete: True`, and `$O/shard.json` has
`"complete": true`. `complete: False`, or a traceback, stops the runner: report it.

**Keepalive.** Cloud machines restart when a session sits idle. Keep the session active for the
whole run with foreground sleep-and-check polling every 3 to 5 minutes; never end the turn
mid-run. Each check prints one line (the run writes no per-key log line; progress is the count of
checkpoint files against the shard's 20,658 to 21,658 (the table above)):

```bash
I=1; O=/tmp/x132b-run/shard-$I
kill -0 $(cat $O.pid) 2>/dev/null && echo alive || echo stopped; find $O/checkpoints -type f -name '*.pkl.gz' | wc -l; tail -1 $O.stdout.log
```

## Checkpoints, pushes and resume

- Each finished key is one file under `$O/checkpoints/`, written atomically.
- At least every 30 minutes and when the shard finishes, push one tarball of the shard's output
  (`checkpoints`, `shard.json`, `run.log`) and its stdout log to `claude/x132-partb-run-ckpt` from a
  second worktree (never commit into the running tree). The first push creates the branch from the
  run branch; every later push and restore builds on `origin/claude/x132-partb-run-ckpt` and never
  resets it. Shards push to their own file, so concurrent pushes only need a rebase:

  ```bash
  cd /home/user/cleverly-tmle
  I=1; O=/tmp/x132b-run/shard-$I; C=/tmp/x132b-ckpt
  if [ ! -d $C ]; then
    git worktree prune
    if git ls-remote --exit-code origin claude/x132-partb-run-ckpt >/dev/null; then
      git fetch origin claude/x132-partb-run-ckpt
      git worktree add $C -B claude/x132-partb-run-ckpt origin/claude/x132-partb-run-ckpt
    else
      git worktree add --no-track $C -B claude/x132-partb-run-ckpt origin/claude/x132-partb-run
    fi
  fi
  mkdir -p $C/run
  tar czf $C/run/shard-$I.tgz --exclude='*.tmp' --warning=no-file-changed --warning=no-file-removed -C /tmp/x132b-run shard-$I shard-$I.stdout.log
  echo "tar exit $?"    # 1 is expected while the run writes; 2 is an error: report it
  cd $C && git add -f run/shard-$I.tgz && git commit -qm "X132 B run shard $I/6 checkpoint $(find $O/checkpoints -type f | wc -l) keys" \
    && { git push -q origin claude/x132-partb-run-ckpt || { git pull -q --rebase origin claude/x132-partb-run-ckpt && git push -q origin claude/x132-partb-run-ckpt; }; }
  ```

  Post each push's commit to the row thread. If `git push` fails server-side ("commit_refs"),
  push the tarball through the REST git data API (guide `environment.md`, cloud sessions).
- After a restart, restore and resume:

  ```bash
  cd /home/user/cleverly-tmle
  I=1; C=/tmp/x132b-ckpt
  git worktree prune
  git fetch origin claude/x132-partb-run-ckpt
  git worktree add $C -B claude/x132-partb-run-ckpt origin/claude/x132-partb-run-ckpt
  mkdir -p /tmp/x132b-run && tar xzf $C/run/shard-$I.tgz -C /tmp/x132b-run && find /tmp/x132b-run/shard-$I/checkpoints -type f | wc -l
  ```

  Then check `git status -s` prints nothing and `HEAD` is the commit above, and run the Run block
  again into the same `$O`. It resumes from the finished keys (`shard.json` records each
  invocation). Never pass `--fresh` to a shard that holds finished keys.

## Merge and finish (shard 6's runner, after all six shards are complete)

Wait until each of shards 1 to 5 has pushed its final tarball (its commit message carries its
full key count from the table above, and its runner has posted `complete: True` to the row
thread). Then restore all six into `/tmp/x132b-run` and merge:

```bash
cd /home/user/cleverly-tmle
C=/tmp/x132b-ckpt; R=tests.canonical.inverse_weight_calibration_longitudinal.regenerate; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
cd $C && git pull -q origin claude/x132-partb-run-ckpt && cd /home/user/cleverly-tmle
for i in 1 2 3 4 5; do tar xzf $C/run/shard-$i.tgz -C /tmp/x132b-run; done
for i in 1 2 3 4 5 6; do grep -q '"complete": true' /tmp/x132b-run/shard-$i/shard.json || { echo "shard $i incomplete: stop"; exit 1; }; done
test -z "$(git status --porcelain)" || { echo "tree dirty: stop"; exit 1; }
.venv/bin/python -m $R --output /tmp/x132b-run/merged --jobs $J \
  --merge /tmp/x132b-run/shard-1 /tmp/x132b-run/shard-2 /tmp/x132b-run/shard-3 \
  /tmp/x132b-run/shard-4 /tmp/x132b-run/shard-5 /tmp/x132b-run/shard-6 \
  2>&1 | tee /tmp/x132b-run/merge.stdout.log
```

The merge refuses unless every shard is complete, ran at this commit under this run's key, and
the six hold all 125,000 keys once. It fits nothing: it joins the checkpoints, writes the
artifacts, the manifest and `run.log` into `/tmp/x132b-run/merged`, and copies them into
`tests/canonical/inverse_weight_calibration_longitudinal/`. It exits non-zero if a gated cell is red, after the
copy.

**Finish in the main tree** (on `claude/x132-partb-run`; nothing else is running): commit everything
the declared run wrote into the study directory, and nothing else:

```bash
cd /home/user/cleverly-tmle
git status -s                       # only paths under tests/canonical/inverse_weight_calibration_longitudinal/
git add tests/canonical/inverse_weight_calibration_longitudinal
git commit -m "X132 declared run of inverse-weight-calibration-longitudinal at 07893b522a"
git push origin claude/x132-partb-run
```

That is: `replicates.parquet`, `summary.csv`, `equivalence.csv`, `performance-tests.csv`,
`property-replicates.parquet` (or its numbered compact parts, if the writer split it),
`properties.csv`, `gates.csv`, `manifest.json`, `run.log`, and the property-failure files
(`property-failures.*`, accounting, witnesses) only if any fit failed. If `git status` shows a
path outside that directory, stop and report. Do not edit any file, do not open a PR.

Report to the row thread: the results commit, the merge's last stdout lines, `gates.csv` (each
cell's count, rate, bound and verdict), and each shard's `seconds` from `shard.json`.
